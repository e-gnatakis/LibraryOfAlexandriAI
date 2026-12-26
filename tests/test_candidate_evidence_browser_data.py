import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import candidate_evidence_dossiers as dossiers
import candidate_intake as intake
class CandidateEvidenceBrowserDataTest(unittest.TestCase):
    def test_exact_pinned_browser_data_and_targets(self):
        raw=(ROOT/'web/candidate-evidence-dossiers.json').read_bytes();self.assertEqual(raw,intake.encode(dossiers.snapshot()));self.assertEqual(intake.digest(raw),'910e8a8d96cd6340d0c255dafe3d1c74963b161d8a9b75a9dfca86075702423c')
        target_raw=(ROOT/'examples/candidate-evidence-browser/frozen-targets.json').read_bytes();self.assertEqual(intake.digest(target_raw),'ea92312acdd369a253e0b432b8f5a281890caaae75443508688b627e01e02eb0');target=json.loads(target_raw)
        for row,g in zip(json.loads(raw)['dossiers'],target['cards'],strict=True):
            c=row['candidate'];self.assertEqual((row['profile'],c['candidate']['id'],c['review_status'],c['calculation']['state'],len(c['obligations'])),tuple(g[k] for k in ('profile','id','review_status','intake_state','obligations')))
