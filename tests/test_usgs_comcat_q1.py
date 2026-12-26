import csv,io,json,sys,tempfile,unittest,statistics,subprocess
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import analyze_usgs_comcat_q1 as usgs
import candidate_intake as intake
import candidate_overlay as historical
import owner_candidate_discovery as owner
BASE=ROOT/usgs.BASE
RESULT='aa0d794501d292fdc4976ec5615f43bf197ff6c0b9faed163c910665845172ac'
QUEUE='c9fbdfe4ce8a9cb33b47883f77020a735bf4412d54c51297a28a092d9081ee79'
DISCOVERY='136d8e8d7ce187fc0363ecc8c070ee52df90349157e38863ca6ff0135d5ede74'

class USGSDepthTest(unittest.TestCase):
    def test_exact_snapshot_and_independent_statistics(self):
        raw=(BASE/'result.json').read_bytes();self.assertEqual(intake.digest(raw),RESULT);self.assertEqual(raw,intake.encode(usgs.calculate()));d=json.loads(raw)
        origin=(BASE/'source.csv').read_bytes();rows=list(csv.DictReader(io.StringIO(origin.decode())));self.assertEqual(len(rows),24);self.assertEqual(len({r['id'] for r in rows}),24)
        self.assertTrue(all(r['status']=='reviewed' and r['type']=='earthquake' and r['net']==r['magSource']==r['locationSource']=='us' and Decimal(r['mag'])>=6 for r in rows))
        self.assertEqual(sum(Decimal(r['mag'])==6 for r in rows),3)
        for g in d['strata']:
            entries=[r for r in rows if r['magType']==g['mag_type']];depth=[Decimal(r['depth']) for r in entries if r['depth']];mag=[Decimal(r['mag']) for r in entries]
            self.assertEqual((len(entries),len(depth),len(entries)-len(depth)),tuple(g[k] for k in ('event_rows','depth_present','depth_missing')))
            self.assertEqual((min(depth),statistics.median(depth),max(depth),min(mag),max(mag)),tuple(Decimal(g[k]) for k in ('depth_min_km','depth_median_km','depth_max_km','magnitude_min','magnitude_max')))
        lines=origin.splitlines(keepends=True)
        for p,r in zip(d['row_provenance'],rows,strict=True):
            self.assertEqual(p['event_id'],r['id']);self.assertEqual(p['line_sha256'],sha256(lines[p['csv_line']-1]).hexdigest())
        for k in ('canonical_promotion_authorized','scientific_truth_established','hazard_prediction','catalog_completeness_established','causal_inference','population_inference','license_independently_verified'):
            self.assertFalse(d[k])
    def test_invalid_units_scope_duplicate_missing_and_pins(self):
        raw=(BASE/'source.csv').read_bytes();rows=list(csv.reader(io.StringIO(raw.decode())))
        def encoded(rs):
            s=io.StringIO();csv.writer(s).writerows(rs);return s.getvalue().encode()
        for field,value in [('depth','10m'),('depth','NaN'),('depth','1001'),('mag','5.99'),('magType','mw'),('locationSource','gcmt'),('magSource','gcmt'),('net','ak'),('status','automatic'),('type','explosion'),('time','2024-04-01T00:00:00Z'),('depth','NA')]:
            a=[list(r) for r in rows];a[1][usgs.FIELDS.index(field)]=value
            with self.subTest(field=field,value=value),self.assertRaises(ValueError):usgs.parse(encoded(a))
        a=[list(r) for r in rows];a[0][3]='depth_m'
        with self.assertRaises(ValueError):usgs.parse(encoded(a))
        a=[list(r) for r in rows];a[2][usgs.FIELDS.index('id')]=a[1][usgs.FIELDS.index('id')]
        with self.assertRaises(ValueError):usgs.parse(encoded(a))
        with self.assertRaises(ValueError):usgs.parse(encoded([rows[0],rows[1][:-1]]))
        a=[list(r) for r in rows];a[1][3]='';r=usgs.summarize(usgs.parse(encoded(a)));mww=r['strata'][1];self.assertEqual((mww['event_rows'],mww['depth_present'],mww['depth_missing']),(23,22,1));self.assertEqual(mww['depth_median_km'],'36.232')
        a=[list(r) for r in rows];a[2][3]='';r=usgs.summarize(usgs.parse(encoded(a)));self.assertIsNone(r['strata'][0]['depth_median_km']);self.assertEqual(r['strata'][0]['depth_missing'],1)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'altered.csv';p.write_bytes(encoded(a));self.assertRaisesRegex(ValueError,'source bytes/header differ',usgs.calculate,p)
    def test_repin_unchanged_statistics_cannot_override_frozen_provenance(self):
        raw=(BASE/'source.csv').read_bytes();original=usgs.summarize(usgs.parse(raw))
        for altered in (raw.replace(b'us6000m0xl', b'us6000m0xq', 1),raw.replace(b'2024 Noto Peninsula, Japan Earthquake',b'2024 Noto Peninsula, Japan EarthquakX',1)):
            self.assertNotEqual(altered,raw);self.assertEqual(len(altered),len(raw))
            self.assertEqual(usgs.summarize(usgs.parse(altered)),original)
            with tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp)/'repinned.csv';p.write_bytes(altered)
                with patch.object(usgs,'SOURCE',intake.digest(altered)),self.assertRaisesRegex(ValueError,'frozen provenance'):
                    usgs.calculate(p)
        with patch.object(usgs,'VERSION',intake.digest(b'2.9.1')),self.assertRaisesRegex(ValueError,'frozen provenance'):
            usgs.calculate()
        with patch.object(usgs,'QUERY',usgs.QUERY.replace('minmagnitude=6','minmagnitude=5')),self.assertRaisesRegex(ValueError,'frozen provenance'):
            usgs.calculate()
    def test_owner_candidate_is_separate_and_historical_unchanged(self):
        candidate=(BASE/'candidate.json').read_bytes();queue=(BASE/'candidate-queue.json').read_bytes();out=(BASE/'owner-discovery.json').read_bytes()
        self.assertEqual(intake.digest(queue),QUEUE);self.assertEqual(intake.digest(out),DISCOVERY);self.assertEqual(queue,intake.encode(intake.queue([candidate])))
        d=owner.reconstruct(BASE,['candidate.json'],'candidate-queue.json',QUEUE);self.assertEqual(out,intake.encode(owner.query(d,'usgs-comcat-2024-q1-us-reviewed-depth-summary')))
        r=json.loads(out)['rows'][0];self.assertEqual(r['calculation']['state'],'NOT_PERFORMED');self.assertEqual(r['review_status'],'UNREVIEWED');self.assertEqual(len(r['obligations']),5);self.assertIsNone(r['candidate']['evidence'][0]['license_declared']);self.assertEqual(r['history'],[])
        self.assertEqual(r['candidate']['evidence'][0]['artifact_sha256'],usgs.SOURCE);self.assertFalse(r['canonical_promotion_authorized'])
        self.assertEqual(intake.digest(intake.encode(historical.query())),'976441c72adb517b15aef3af177bcff6a44dadc9f81ac9f844f162437f7fb314')
        with tempfile.TemporaryDirectory(prefix='usgs-owner-replay-') as tmp:
            p=Path(tmp);(p/'candidate.json').write_bytes(candidate)
            result=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/candidate_intake.py'),'submit',str(p/'candidate.json'),'--output-dir',str(p/'queue')],capture_output=True);self.assertEqual(result.returncode,0,result.stderr);self.assertEqual((p/'queue/queue.json').read_bytes(),queue)
            result=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/owner_candidate_discovery.py'),'--root',str(p),'--candidate','candidate.json','--queue','queue/queue.json','--queue-sha256',QUEUE,'--id',r['candidate']['id'],'--json'],capture_output=True);self.assertEqual(result.returncode,0,result.stderr);self.assertEqual(result.stdout,out)
if __name__=='__main__':unittest.main()
