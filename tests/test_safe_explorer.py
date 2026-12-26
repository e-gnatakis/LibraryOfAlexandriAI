import http.client,json,sys,tempfile,shutil,threading,unittest
from unittest.mock import patch
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import safe_explorer as f
import local_query_api as api
class SafeExplorerTest(unittest.TestCase):
    def run_server(self,callback):
        with f.server(0) as server:
            self.assertEqual(server.server_address[0],"127.0.0.1")
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:callback(server.server_address[1])
            finally:server.shutdown();thread.join(5)
    def get(self,port,path,headers=None,method="GET"):
        c=http.client.HTTPConnection("127.0.0.1",port,timeout=5)
        try:
            c.request(method,path,headers=headers or {});r=c.getresponse();return r.status,r.read(),r.headers
        finally:c.close()
    def test_all_135_actual_asset_bytes_and_query_parity(self):
        rows=f.preflight();self.assertEqual(len(rows),135)
        def run(port):
            for path,row in rows.items():
                status,raw,headers=self.get(port,"/"+path)
                self.assertEqual(status,200,path);self.assertEqual(api.digest(raw),row["sha256"]);self.assertEqual(headers["Content-Type"],row["content_type"])
            status,raw,headers=self.get(port,"/web/?record=exp019-correlations")
            self.assertEqual(status,200);self.assertEqual(raw,(ROOT/"web/index.html").read_bytes());self.assertIn("frame-ancestors 'none'",headers["Content-Security-Policy"])
            status,raw,headers=self.get(port,"/experiments/noema-quantity-bridge/README.md")
            self.assertEqual(status,200);self.assertEqual(api.digest(raw),"b03ad43d0321a52305f9fd12df80a50000e44d9b0e411c8776d7e5f0cc0694b0")
            self.assertEqual(self.get(port,"/experiments/noema-quantity-bridge/palmer/normalized.json")[0],404)
            cases=json.loads((ROOT/"examples/local-query-api/frozen-targets.json").read_bytes())["cases"]
            for c in cases:self.assertEqual(api.digest(api.verify_client(port,c["target"])),c["expected_body_sha256"])
        self.run_server(run)
    def test_all_declared_html_css_dependencies_allowlisted(self):
        from html.parser import HTMLParser
        import posixpath,re
        rows=f.manifest()
        class Assets(HTMLParser):
            def __init__(self):super().__init__();self.urls=[]
            def handle_starttag(self,tag,attrs):
                a=dict(attrs)
                if tag in ("script","img") and a.get("src"):self.urls.append(a["src"])
                elif tag=="link" and a.get("rel") in ("stylesheet","icon"):self.urls.append(a["href"])
        checked=0
        for path in rows:
            if path.endswith(".html"):
                parser=Assets();parser.feed((ROOT/path).read_text())
                for url in parser.urls:
                    resolved=posixpath.normpath(posixpath.join(posixpath.dirname(path),url))
                    self.assertIn(resolved,rows,(path,url));checked+=1
            if path.endswith(".css"):
                for url in re.findall(r"url\(([^)]+)\)",(ROOT/path).read_text()):
                    url=url.strip().strip("'\"")
                    if not url.startswith("data:"):
                        self.assertIn(posixpath.normpath(posixpath.join(posixpath.dirname(path),url)),rows,(path,url));checked+=1
        self.assertGreaterEqual(checked,36)
    def test_no_root_git_untracked_or_arbitrary_paths(self):
        def run(port):
            for path in ("/","/.git/config","/scripts/safe_explorer.py","/README.md","/web/README.md","/registry/","/assets/","/web/../registry/entities.json","/web/%2e%2e/registry/entities.json","/web/index.html?file=.git/config","/web/index.html?record=one&record=two","/web/index.html?record=%ZZ"):
                self.assertIn(self.get(port,path)[0],(400,404),path)
            self.assertEqual(self.get(port,"/web/",{"Host":"evil.example"})[0],403)
            self.assertEqual(self.get(port,"/web/",{"Origin":"https://evil.example"})[0],403)
            self.assertEqual(self.get(port,"/web/",method="POST")[0],405)
        self.run_server(run)
    def test_untracked_and_changed_symlinked_assets_fail_on_actual_socket(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);(d/f.MANIFEST_PATH).parent.mkdir(parents=True)
            shutil.copyfile(ROOT/f.MANIFEST_PATH,d/f.MANIFEST_PATH)
            for path in f.manifest():
                dest=d/path;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/path,dest)
            for path in ("examples/manual-bibliography", "examples/manual-paper-candidates"):
                shutil.copytree(ROOT/path,d/path)
            shutil.copyfile(ROOT/"examples/research-candidate-catalog.json",d/"examples/research-candidate-catalog.json")
            (d/"web/private-untracked.json").write_text("PRIVATE")
            with patch.object(f,"ROOT",d):
                def run(port):
                    self.assertEqual(self.get(port,"/web/private-untracked.json")[0],404)
                    self.assertEqual(self.get(port,"/examples/codata-metrology/candidate-queue.json")[0],404)
                    self.assertEqual(self.get(port,"/examples/manual-bibliography/count-catcher-v1.json")[0],404)
                    for name in ("codata2022-stefan-bibliography.json", "stefan-boltzmann-prefix-claim.json", "stefan-boltzmann-prefix-report.json", "stefan-boltzmann-prefix-source-metadata.json", "atg-unit-distance-bridge-claim.json", "atg-unit-distance-bridge-report.json", "atg-unit-distance-bridge-source-metadata.json", "atg-unit-distance-bridge-candidate.md", "alpoge-n0-planar-obstruction-claim.json", "alpoge-n0-planar-obstruction-report.json", "alpoge-n0-planar-obstruction-source-metadata.json", "alpoge-n0-planar-obstruction-candidate.md", "alpoge-n0-planar-distortion-claim.json", "alpoge-n0-planar-distortion-report.json", "alpoge-n0-planar-distortion-candidate.md"):
                        self.assertEqual(self.get(port,"/examples/manual-bibliography/"+name)[0],404)
                    self.assertEqual(self.get(port,"/web/research-candidates.json")[0],200)
                    note=d/"examples/manual-bibliography/count-catcher-v1.json";raw=note.read_bytes();note.write_bytes(raw+b" ")
                    self.assertEqual(self.get(port,"/web/research-candidates.json")[0],503)
                    note.write_bytes(raw)
                    report=d/"examples/manual-bibliography/stefan-boltzmann-prefix-report.json";raw=report.read_bytes();report.write_bytes(raw+b" ")
                    self.assertEqual(self.get(port,"/web/research-candidates.json")[0],503)
                    report.write_bytes(raw)
                    self.assertEqual(self.get(port,"/web/research-candidates.json")[0],200)
                    report=d/"examples/manual-bibliography/atg-unit-distance-bridge-report.json";raw=report.read_bytes();report.write_bytes(raw+b" ")
                    self.assertEqual(self.get(port,"/web/research-candidates.json")[0],503)
                    report.write_bytes(raw)
                    self.assertEqual(self.get(port,"/web/research-candidates.json")[0],200)
                    for name in ("alpoge-n0-planar-obstruction-report.json", "alpoge-n0-planar-obstruction-claim.json", "alpoge-n0-planar-distortion-report.json", "alpoge-n0-planar-distortion-claim.json"):
                        target=d/"examples/manual-bibliography"/name;raw=target.read_bytes();target.write_bytes(raw+b" ")
                        self.assertEqual(self.get(port,"/web/research-candidates.json")[0],503)
                        target.write_bytes(raw)
                        self.assertEqual(self.get(port,"/web/research-candidates.json")[0],200)
                    snap=d/"web/research-candidates.json";raw=snap.read_bytes();snap.write_bytes(raw+b" ")
                    self.assertEqual(self.get(port,"/web/research-candidates.json")[0],503)
                    snap.write_bytes(raw)
                    candidate=d/"web/candidate-overlay.json";original=candidate.read_bytes();candidate.write_bytes(original+b"tamper")
                    self.assertEqual(self.get(port,"/web/candidate-overlay.json")[0],503)
                    candidate.unlink();self.assertEqual(self.get(port,"/web/candidate-overlay.json")[0],503)
                    evidence=d/"web/candidate-evidence-dossiers.json";original=evidence.read_bytes();evidence.write_bytes(original+b"tamper")
                    self.assertEqual(self.get(port,"/web/candidate-evidence-dossiers.json")[0],503)
                    evidence.unlink();self.assertEqual(self.get(port,"/web/candidate-evidence-dossiers.json")[0],503)
                    catalog=d/"web/cross-project-evidence.json";catalog.write_bytes(catalog.read_bytes()+b"tamper")
                    self.assertEqual(self.get(port,"/web/cross-project-evidence.json")[0],503)
                    catalog.unlink();self.assertEqual(self.get(port,"/web/cross-project-evidence.json")[0],503)
                    self.assertEqual(self.get(port,"/experiments/formal-affine-bundle/actual-recheck.json")[0],404)
                    p=d/"web/index.html";raw=p.read_bytes();p.write_bytes(raw+b"tamper")
                    status,body,_=self.get(port,"/web/index.html");self.assertEqual(status,503);self.assertNotIn(b"tamper",body)
                    p.unlink();p.symlink_to(ROOT/"web/index.html")
                    self.assertEqual(self.get(port,"/web/index.html")[0],503)
                self.run_server(run)
if __name__=="__main__":unittest.main()
