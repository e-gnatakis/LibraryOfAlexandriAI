import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import candidate_overlay as overlay
import candidate_intake as intake
class CandidateBrowserDataTest(unittest.TestCase):
    def test_exact_recomputed_cli_archive(self):
        raw=(ROOT/'web/candidate-overlay.json').read_bytes()
        self.assertEqual(raw,intake.encode(overlay.query()))
        self.assertEqual(intake.digest(raw),'976441c72adb517b15aef3af177bcff6a44dadc9f81ac9f844f162437f7fb314')
        self.assertEqual((ROOT/'examples/candidate-overlay-browser/frozen-query-targets.json').read_bytes(),(ROOT/'examples/candidate-overlay/frozen-expectations.json').read_bytes())
