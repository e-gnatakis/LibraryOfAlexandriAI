import csv,io,json,sys,tempfile,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import compare_usgs_snapshot as drift
import analyze_usgs_comcat_q1 as usgs
import candidate_intake as intake
BASE=ROOT/drift.BASE
OLD=(ROOT/usgs.BASE/'source.csv').read_bytes()
PINS={'actual-repeat':'58e4370029f42cad438d6b12814ec5332b9d8a9de3c9858e8fed292f38073d49','synthetic-reordered':'fd9ba73b3a3547caa223f8d3169b20ac50e23f3162a82e8b64832452a32901c0','synthetic-drift':'eb50db3689cf0830b6218ba280b642728ff5416033624dd7f7c2529ae037bc63'}

class USGSSnapshotDriftTest(unittest.TestCase):
    def test_exact_frozen_actual_repeat_and_synthetic_controls(self):
        for case,pin in PINS.items():
            raw=(BASE/(case+'-result.json')).read_bytes();self.assertEqual(intake.digest(raw),pin);self.assertEqual(raw,intake.encode(drift.archived(case)))
        actual=drift.archived('actual-repeat');self.assertEqual(actual['classification'],'SAME_BYTES');self.assertEqual(actual['old_source_sha256'],actual['alternate_source_sha256']);self.assertEqual(actual['comparison_provenance']['case'],'ACTUAL_RETRIEVAL_RECORDED');self.assertFalse(actual['row_order_changed'])
        reorder=drift.archived('synthetic-reordered');self.assertEqual(reorder['classification'],'REORDERED_IDENTICAL_ROWS');self.assertTrue(reorder['row_order_changed']);self.assertFalse(reorder['alternate_time_ordered'])
        altered=drift.archived('synthetic-drift');self.assertEqual(altered['comparison_provenance']['case'],'SYNTHETIC_TEST_ONLY');self.assertEqual(altered['added_ids'],['ussynthetic1']);self.assertEqual(altered['removed_ids'],['us6000m0xm']);self.assertEqual(altered['changed_fields'],[{'event_id':'us6000m0xl','fields':[{'field':'depth','old':'10','new':'11'},{'field':'updated','old':'2026-12-23T11:05:45.235Z','new':'2026-12-26T05:16:00.000Z'}]}])
        for d in (actual,reorder,altered):self.assertFalse(d['canonical_promotion_authorized']);self.assertFalse(d['scientific_review_performed']);self.assertFalse(d['network_used'])
        self.assertEqual(intake.digest(intake.encode(usgs.calculate())),'aa0d794501d292fdc4976ec5615f43bf197ff6c0b9faed163c910665845172ac')
    def test_caller_exact_diff_and_serialization_or_row_removal(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'new.csv';p.write_bytes((BASE/'synthetic-drift.csv').read_bytes());pin=intake.digest(p.read_bytes())
            cmd=[sys.executable,'-B',str(ROOT/'scripts/compare_usgs_snapshot.py'),'compare','--alternate',str(p),'--alternate-sha256',pin,'--query-url',usgs.QUERY,'--api-version','2.9.0'];res=subprocess.run(cmd,capture_output=True);self.assertEqual(res.returncode,0,res.stderr);out=json.loads(res.stdout);self.assertEqual(out['comparison_provenance']['case'],'CALLER_SUPPLIED_UNAUTHENTICATED');self.assertEqual(out['changed_fields'],drift.archived('synthetic-drift')['changed_fields']);self.assertNotIn(tmp,res.stdout.decode())
        # The same fields, with different CSV quoting/newlines, are not record changes.
        rows=list(csv.reader(io.StringIO(OLD.decode())));s=io.StringIO(newline='');csv.writer(s,quoting=csv.QUOTE_ALL).writerows(rows);changed=s.getvalue().encode();d=drift.compare(changed,intake.digest(changed),usgs.QUERY,'2.9.0');self.assertEqual(d['classification'],'SERIALIZATION_ONLY');self.assertFalse(d['row_order_changed']);self.assertEqual(d['changed_fields'],[])
        header=OLD.splitlines(keepends=True)[0];empty=drift.compare(header,intake.digest(header),usgs.QUERY,'2.9.0');self.assertEqual(empty['alternate_event_rows'],0);self.assertEqual(len(empty['removed_ids']),24);self.assertEqual(empty['classification'],'RECORDS_CHANGED')
    def test_invalid_alternate_repins_and_query_scope(self):
        def encoded(rs):
            s=io.StringIO(newline='');csv.writer(s).writerows(rs);return s.getvalue().encode()
        rows=list(csv.reader(io.StringIO(OLD.decode())))
        for field,value in [('depth','10m'),('mag','5.99'),('magType','mw'),('locationSource','gcmt'),('status','automatic'),('type','explosion'),('time','2024-04-01T00:00:00Z'),('place','\u202e deception')]:
            a=[list(r) for r in rows];a[1][usgs.FIELDS.index(field)]=value;raw=encoded(a)
            with self.subTest(field=field),self.assertRaises(ValueError):drift.compare(raw,intake.digest(raw),usgs.QUERY,'2.9.0')
        a=[list(r) for r in rows];a[2][usgs.FIELDS.index('id')]=a[1][usgs.FIELDS.index('id')];raw=encoded(a)
        with self.assertRaises(ValueError):drift.compare(raw,intake.digest(raw),usgs.QUERY,'2.9.0')
        with self.assertRaises(ValueError):drift.compare(OLD,'0'*64,usgs.QUERY,'2.9.0')
        with self.assertRaises(ValueError):drift.compare(OLD,intake.digest(OLD),usgs.QUERY.replace('minmagnitude=6','minmagnitude=5'),'2.9.0')
        with self.assertRaises(ValueError):drift.compare(OLD,intake.digest(OLD),usgs.QUERY,'2.9.1')
if __name__=='__main__':unittest.main()
