#!/usr/bin/env python3
"""One fixed, noncanonical verification-to-Explorer journey; no installation."""
import argparse
from hashlib import sha1, sha256
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]
# Also support an isolated main interpreter (python -I -B).
sys.path.insert(0, str(ROOT/'scripts'))
AXIOM_COMMIT = 'aa6dd5fa90c30fc007edadfdd718fcf741e561ec'
AXIOM_TREE = '216367842b00250ecdb903f9518955be0d355f3a'
AXIOM_CASE = 'research/stefan-boltzmann-prefix/'
BASE = 'examples/manual-bibliography/'
NOTE = BASE + 'codata2022-stefan-bibliography.json'
CLAIM = BASE + 'stefan-boltzmann-prefix-claim.json'
META = BASE + 'stefan-boltzmann-prefix-source-metadata.json'
REPORT = BASE + 'stefan-boltzmann-prefix-report.json'
PINS = {NOTE:'3dee01c8796710cee4d11b5f5abc6d84a5b67d97cabb0e5d7c61c1ce874b0863',
        CLAIM:'5fb5054c09c0b2d1ce80881b7767444b11d5883428ed29febc138fe00f24d57f',
        META:'e60de5e06435c58a71d1081cb77985754eeac908caf47b6722b5f0db1bfd2ee0',
        REPORT:'cd19771b0b80c5f31d3ae88a9b705839ad13053861094aedf36ea789631bf2cd'}
REPLAY_PIN = '76b022d71e83334396f607efe5b0157b8075a568dd7779705cefe3614d47957c'
TEST_PIN = '6e2764e618c9ef315c240bec27c0a5e95e9803817b9d7ca6c0a3e94dbf79e812'
CATALOG_PIN = '05b2b31e081ddf01d3060383371f216c1c2334212208692372592e5fc9371973'
SNAPSHOT_PIN = 'b93647c267ee3daee0cfc5649a0a7607e3d11e7886d8fd1f308d24b42f3f2168'
SAFE_PIN = '6bf172f46b0c50b37c3dfd7ec21374636685a86abafcda8e3c46aaa6fec13da2'
QUERY = '10.1063/5.0279860'
IDENTITY = 'stefan-boltzmann-codata2022-prefix-01'
LAUNCH = '''import importlib, runpy, sys
from pathlib import Path
src, script, metadata, pin = sys.argv[1:]
src = Path(src).resolve()
sys.path.insert(0,str(src))
for name,file in (('axiom','__init__.py'),('axiom.exact','exact.py'),('axiom.bernstein_interval','bernstein_interval.py'),('axiom.bernstein_certificate','bernstein_certificate.py')):
    mod=importlib.import_module(name)
    if Path(mod.__file__).resolve()!=src/'axiom'/file:
        raise RuntimeError('unexpected AXIOM module origin')
sys.argv=[script,'--source-metadata',metadata,'--source-metadata-sha256',pin]
runpy.run_path(script,run_name='__main__')'''

class Blocked(ValueError):
    pass

def require(ok, message):
    if not ok:
        raise ValueError(message)

def source_tree(path, git_raw):
    """Check all actual importable source/schema bytes against the fixed Git tree."""
    expected = {}
    entries = git_raw('ls-tree','-r','-z','-l','HEAD','--','src').split(b'\0')
    require(entries[-1]==b'', 'malformed source tree listing')
    for entry in entries[:-1]:
        info,name=entry.split(b'\t',1)
        mode,kind,oid,size=info.split()
        name=name.decode('utf-8');rel=Path(name)
        size=int(size)
        require(mode in (b'100644',b'100755') and kind==b'blob' and
                len(oid)==40 and all(c in b'0123456789abcdef' for c in oid) and
                rel.parts and rel.parts[0]=='src' and not rel.is_absolute() and
                not any(part in ('..','.') for part in rel.parts) and
                rel.as_posix()==name and name not in expected and 0<=size<=16*1024*1024,
                'unsafe or unexpected pinned source entry')
        expected[name]=(oid.decode('ascii'),size)
    require(len(expected)==117 and sum(size for _,size in expected.values())==835327,
            'unexpected pinned source inventory')
    expected_dirs={p.as_posix() for name in expected for p in Path(name).parents
                   if p.parts and p.parts[0]=='src'}
    actual,actual_dirs=set(),set()
    source=path/'src'
    require(stat.S_ISDIR(source.lstat().st_mode) and source.resolve()==source,
            'symlinked or invalid source root')
    def walk_error(exc):
        raise exc
    for directory,dirs,names in os.walk(source,followlinks=False,onerror=walk_error):
        d=Path(directory)
        require(stat.S_ISDIR(d.lstat().st_mode) and d.resolve()==d,'symlinked source directory')
        actual_dirs.add(d.relative_to(path).as_posix())
        for name in dirs:
            require(stat.S_ISDIR((d/name).lstat().st_mode),'non-directory or symlinked source directory')
        for name in names:
            f=d/name
            require(stat.S_ISREG(f.lstat().st_mode),'nonregular or symlinked source file')
            actual.add(f.relative_to(path).as_posix())
    require(actual==set(expected) and actual_dirs==expected_dirs,
            'missing or unexpected source entries, including ignored caches')
    for name,(oid,size) in expected.items():
        f=path/name;initial=f.lstat()
        require(f.resolve()==f and stat.S_ISREG(initial.st_mode) and initial.st_size==size,
                'pinned source file type or size differs')
        flags=os.O_RDONLY | getattr(os,'O_BINARY',0) | getattr(os,'O_NONBLOCK',0) | getattr(os,'O_NOFOLLOW',0)
        with os.fdopen(os.open(f,flags),'rb') as stream:
            opened=os.fstat(stream.fileno())
            require(stat.S_ISREG(opened.st_mode) and opened.st_size==size and
                    (opened.st_dev,opened.st_ino)==(initial.st_dev,initial.st_ino),
                    'pinned source file changed during open')
            raw=stream.read(size+1)
        require(len(raw)==size and sha1(b'blob '+str(size).encode('ascii')+b'\0'+raw,usedforsecurity=False).hexdigest()==oid,
                'actual source bytes differ from pinned Git blob')

def checkout(path):
    path = path.resolve()
    env = {k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
    def git_raw(*args):
        return subprocess.check_output(['git','--no-optional-locks','--no-replace-objects','-C',str(path),*args], env=env, stderr=subprocess.DEVNULL, timeout=20)
    def git(*args):
        return git_raw(*args).decode('utf-8').strip()
    try:
        require(path.is_dir() and Path(git('rev-parse','--show-toplevel')).resolve()==path and
                git('rev-parse','HEAD')==AXIOM_COMMIT and git('rev-parse','HEAD^{tree}')==AXIOM_TREE and
                not git('status','--porcelain','--untracked-files=all'), 'expected exact clean Git checkout')
        flags=git_raw('ls-files','-v','-z').split(b'\0')
        require(flags[-1]==b'' and len(flags[:-1])==802 and all(entry.startswith(b'H ') for entry in flags[:-1]),
                'hidden or unexpected Git index flags')
        source_tree(path,git_raw)
    except ValueError as exc:
        raise Blocked(str(exc)) from exc
    except (OSError,subprocess.SubprocessError) as exc:
        raise Blocked('requires authorized clean exact AXIOM #92 checkout') from exc
    return path

def verify(path):
    from inspect_evidence import checked, read_json
    from candidate_intake import encode
    import research_candidate_catalog as catalog
    import safe_explorer as safe
    from local_acceptance import get, registry_hashes
    before = registry_hashes()
    canon = lambda: read_json((ROOT/'registry/verification-records.json').read_bytes())['verification_records']
    require(canon()==[], 'canonical registry differs')
    raws = {f:checked(ROOT,f,pin) for f,pin in PINS.items()}
    require(raws[META]==checked(path,AXIOM_CASE+'source-metadata.json',PINS[META]) and
            raws[REPORT]==checked(path,AXIOM_CASE+'report.json',PINS[REPORT]) and len(raws[REPORT])==5575,
            'pinned AXIOM archive differs')
    checked(path,AXIOM_CASE+'replay.py',REPLAY_PIN)
    checked(ROOT,'tests/test_stefan_boltzmann_manual_candidate.py',TEST_PIN)
    tmp_parent=Path(tempfile.gettempdir()).resolve()
    if any(tmp_parent.is_relative_to(r) for r in (ROOT,path)):
        raise Blocked('temporary directory must be outside both repositories')
    with tempfile.TemporaryDirectory(prefix='stefan-replay-') as name:
        tmp=Path(name)
        opts=[sys.executable,'-I','-B','-X','pycache_prefix='+str(tmp/'cache')]
        def native(source,pin):
            args=[*opts,'-c',LAUNCH,str(path/'src'),str(path/AXIOM_CASE/'replay.py'),str(source),pin]
            return subprocess.run(args,cwd=tmp,capture_output=True,timeout=60)
        r=native(ROOT/META,PINS[META])
        require(r.returncode==0 and not r.stderr and r.stdout==raws[REPORT],
                'actual source-direct AXIOM replay differs from archived bytes')
        altered=read_json(raws[META]);altered['constants']['c']['num']+=1
        bad=tmp/'repinned-altered-source.json';bad.write_bytes(encode(altered))
        r=native(bad,sha256(bad.read_bytes()).hexdigest())
        require(r.returncode==2 and not r.stdout and b'source metadata differs from independently frozen version' in r.stderr,
                'actual repinned source mutation was not refused at source gate')
        tests=subprocess.run([*opts,'-m','unittest','discover','-s',str(ROOT/'tests'),'-p','test_stefan_boltzmann_manual_candidate.py','-v'],cwd=tmp,capture_output=True,timeout=60)
        require(tests.returncode==0 and b'Ran 3 tests' in tests.stderr and tests.stderr.endswith(b'\nOK\n'),
                'existing independent archive/scope tests failed or skipped')
    require(catalog.PIN==CATALOG_PIN and safe.MANIFEST==SAFE_PIN,'presentation manifest differs')
    snapshot=checked(ROOT,'web/research-candidates.json',SNAPSHOT_PIN)
    view=catalog.catalog()
    require(encode(view)==snapshot and len(snapshot)==69940 and
            view['coverage']=={'bibliographic_identities':6,'claim_candidates':8} and
            sum(len(c['reports']) for c in view['claims'])==10 and
            all(view[k] is False for k in ('network_used','report_replay_performed','registry_mutated','scientific_truth_established','canonical_promotion_authorized')),
            'catalog export or scope differs')
    query=catalog.catalog(query=QUERY)
    require(len(query['bibliography'])==len(query['claims'])==1,'Stefan search differs')
    bib,row=query['bibliography'][0],query['claims'][0]
    require(bib['identity']=='doi:'+QUERY and bib['status']=='DISCOVERED' and bib['claim_status'] is None and
            bib['archive']['sha256']==PINS[NOTE] and bib['calculation_status']=='NOT_PERFORMED' and
            row['candidate']['id']==IDENTITY and row['archive']['sha256']==PINS[CLAIM] and
            row['review_status']=='UNREVIEWED' and row['calculation_status']=='NOT_PERFORMED' and
            row['canonical_promotion_authorized'] is False and len(row['reports'])==1 and
            row['reports'][0]['sha256']==PINS[REPORT] and row['reports'][0]['status']=='ARCHIVED_SCOPED_RESULT' and
            row['reports'][0]['replayed_by_view'] is False,'distinct archival statuses differ')
    with safe.server(0) as server:
        require(server.server_address[0]=='127.0.0.1' and len(server.reviewed_assets)==135,'unexpected reviewed launcher scope')
        port=server.server_address[1];thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            status,raw,header=get(port,'/web/research-candidates.json')
            require(status==200 and raw==snapshot and header==SNAPSHOT_PIN,'actual loopback presentation differs')
            require(all(get(port,'/'+f)[0]==404 for f in PINS),'raw candidate artifact route exposed')
        finally:
            server.shutdown();thread.join(10)
    try:
        checkout(path)
    except Blocked as exc:
        raise ValueError('AXIOM checkout changed during execution') from exc
    require(registry_hashes()==before and canon()==[],'registry mutated or canonical count differs')
    return {'status':'PASS','presentation_acceptance_version':'0.9','claim_id':IDENTITY,'axiom_commit':AXIOM_COMMIT,'axiom_tree':AXIOM_TREE,
            'execution_mode':'isolated_source_direct','actual_axiom_replay_performed':True,
            'source_tree_files_verified_before_and_after':117,'source_tree_bytes_verified_before_and_after':835327,
            'report_bytes':5575,'artifact_sha256':PINS,'repinned_source_mutation_refused':True,
            'independent_archive_scope_tests_passed':3,'catalog_manifest_sha256':CATALOG_PIN,
            'catalog_snapshot_sha256':SNAPSHOT_PIN,'safe_manifest_sha256':SAFE_PIN,
            'actual_loopback_snapshot_match':True,'raw_artifact_routes_denied':4,
            'bibliographic_identities':6,'claim_candidates':8,'archived_reports':10,'canonical_records':0,
            'catalog_view_replayed_report':False,'browser_execution_performed':False,
            'bibliographic_status':'DISCOVERED','candidate_review_status':'UNREVIEWED','candidate_intake_calculation':'NOT_PERFORMED',
            'source_binary_sha256':None,'source_identity_authenticated':False,'physical_law_derived':False,
            'source_formula_and_analytic_premises_assumed':True,'analytic_and_source_mapping_native_verified':False,
            'scientific_truth_established':False,'canonical_promotion_authorized':False,
            'registry_mutated':False,'fresh_install_performed':False,'external_source_retrieval_performed':False}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--axiom-source',required=True,type=Path);a=p.parse_args()
    try:
        path=checkout(a.axiom_source)
        try:
            if version('jsonschema')!='4.26.0':raise Blocked('requires existing jsonschema 4.26.0')
        except PackageNotFoundError as exc:
            raise Blocked('requires existing jsonschema 4.26.0') from exc
        result=verify(path)
    except Blocked as exc:
        p.exit(3,'BLOCKED: '+str(exc)+'\n')
    except (ValueError,OSError,KeyError,TypeError,ImportError,subprocess.SubprocessError) as exc:
        p.exit(2,'FAILED: '+str(exc)+'\n')
    sys.stdout.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')

if __name__=='__main__':main()
