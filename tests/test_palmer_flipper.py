import csv,io,json,sys,tempfile,unittest,subprocess
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import analyze_palmer_flipper as flipper
import candidate_intake as intake
import candidate_overlay as old
import owner_candidate_discovery as owner

BASE=ROOT/'examples/palmer-flipper'
SOURCE=ROOT/'data/palmer-penguins/penguins_raw.csv'
RESULT='1be17f8307e75dcdc31b737c250d0a7bc0ebd0264c9e6ba4f978af5bda87629e'
QUEUE='0d386d59242dec866a7bfea94c99218145b706a2344e4cd6686322b177d13c79'
DISCOVERY='9e7c40e67ba2b91efd0bff1b5955bf7bb079856c1ae5d9135ec6a3641ad337da'

class PalmerFlipperTest(unittest.TestCase):
    def test_exact_oracle_and_independent_source_recalculation(self):
        raw=(BASE/'result.json').read_bytes();self.assertEqual(intake.digest(raw),RESULT);self.assertEqual(raw,intake.encode(flipper.calculate()))
        d=json.loads(raw);source=list(csv.DictReader(io.StringIO(SOURCE.read_text())))
        means={}
        for group in d['species']:
            entries=[r for r in source if r['Species']==group['species']];included=[r for r in entries if r['Flipper Length (mm)']!='NA'];values=[int(r['Flipper Length (mm)']) for r in included]
            self.assertEqual((len(entries),len(included),sum(values),min(values),max(values)),tuple(group[k] for k in ['source_rows','included_rows','sum_mm','min_mm','max_mm']))
            means[group['species']]=Fraction(sum(values),len(included));self.assertEqual(str(means[group['species']]),group['mean_mm'])
            self.assertEqual(sum(r['Sex']=='NA' for r in included),group['included_missing_sex_rows'])
            self.assertEqual([[r['studyName'],r['Sample Number'],r['Individual ID']] for r in entries if r['Flipper Length (mm)']=='NA'],group['missing_keys'])
        self.assertEqual(sum(r['Flipper Length (mm)']=='NA' for r in source),2)
        for c in d['contrasts']:
            self.assertEqual(str(means[c['minuend']]-means[c['subtrahend']]),c['difference_mm'])
        self.assertEqual((d['source_rows'],d['included_rows'],d['missing_flipper_rows']),(344,342,2))
        self.assertFalse(d['population_inference']);self.assertFalse(d['causal_inference']);self.assertFalse(d['raw_measurement_replication']);self.assertFalse(d['canonical_promotion_authorized'])
    def test_malformed_unit_duplicate_and_missing_value_controls(self):
        raw=SOURCE.read_bytes();rows=list(csv.reader(io.StringIO(raw.decode())))
        def encoded(rs):
            s=io.StringIO();csv.writer(s).writerows(rs);return s.getvalue().encode()
        for value in ('0','-1','1.2','','na',' 181'):
            altered=[list(r) for r in rows];altered[1][11]=value
            with self.subTest(value=value),self.assertRaises(ValueError):flipper.parse(encoded(altered))
        altered=[list(r) for r in rows];altered[0][11]='Flipper Length (cm)'
        with self.assertRaises(ValueError):flipper.parse(encoded(altered))
        with self.assertRaises(ValueError):flipper.parse(encoded(rows+[rows[1]]))
        altered=[list(r) for r in rows];altered[2][6]=altered[1][6]
        with self.assertRaises(ValueError):flipper.parse(encoded(altered))
        with self.assertRaises(ValueError):flipper.parse(encoded([rows[0],rows[1][:-1]]))
        altered=[list(r) for r in rows];old_val=int(altered[1][11]);altered[1][11]='NA';out=flipper.summarize(flipper.parse(encoded(altered)))
        self.assertEqual((out['included_rows'],out['missing_flipper_rows']),(341,3));self.assertEqual(out['species'][0]['sum_mm'],28683-old_val)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'altered.csv';p.write_bytes(encoded(altered));self.assertRaisesRegex(ValueError,'source SHA-256 mismatch',flipper.calculate,p)
    def test_actual_owner_discovery_and_historical_proposal_preserved(self):
        candidate=(BASE/'candidate.json').read_bytes();queue=(BASE/'candidate-queue.json').read_bytes();out=(BASE/'owner-discovery.json').read_bytes()
        self.assertEqual(intake.digest(queue),QUEUE);self.assertEqual(intake.digest(out),DISCOVERY);self.assertEqual(queue,intake.encode(intake.queue([candidate])))
        d=owner.reconstruct(BASE,['candidate.json'],'candidate-queue.json',QUEUE);self.assertEqual(out,intake.encode(owner.query(d,'palmer-penguins-flipper-length-observed-species-means')))
        r=json.loads(out)['rows'][0];self.assertEqual(r['calculation']['state'],'NOT_PERFORMED');self.assertEqual(r['review_status'],'UNREVIEWED');self.assertEqual(len(r['obligations']),4);self.assertEqual(r['history'],[])
        self.assertEqual(r['candidate']['evidence'][0]['artifact_sha256'],flipper.SOURCE_PIN);self.assertFalse(r['license_independently_verified']);self.assertFalse(r['canonical_promotion_authorized'])
        self.assertEqual(intake.digest(intake.encode(old.query())),'976441c72adb517b15aef3af177bcff6a44dadc9f81ac9f844f162437f7fb314')
        historical=old.query(candidate_id='palmer-penguins-flipper-length-proposed-comparison')['rows'][0]
        self.assertEqual(historical['calculation']['state'],'NOT_PERFORMED');self.assertEqual(historical['review_status'],'UNREVIEWED')
        with tempfile.TemporaryDirectory(prefix='flipper-owner-replay-') as tmp:
            p=Path(tmp);(p/'candidate.json').write_bytes(candidate)
            result=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/candidate_intake.py'),'submit',str(p/'candidate.json'),'--output-dir',str(p/'queue')],capture_output=True)
            self.assertEqual(result.returncode,0,result.stderr);self.assertEqual((p/'queue/queue.json').read_bytes(),queue)
            result=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/owner_candidate_discovery.py'),'--root',str(p),'--candidate','candidate.json','--queue','queue/queue.json','--queue-sha256',QUEUE,'--id',r['candidate']['id'],'--json'],capture_output=True)
            self.assertEqual(result.returncode,0,result.stderr);self.assertEqual(result.stdout,out)
if __name__=='__main__':unittest.main()
