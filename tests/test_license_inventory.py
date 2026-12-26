import json,sys,tempfile,shutil,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import license_inventory as f
PIN="cc2bb974130dcbe0169dc17d2509802066b14d66c0cdee4a6ec99e7e3aa4d24c"
class InventoryTest(unittest.TestCase):
    def test_exact_frozen_inventory_and_unresolved_terms(self):
        raw=(ROOT/f.BASE/"inventory.json").read_bytes()
        self.assertEqual(f.digest(raw),PIN);self.assertEqual(raw,f.encode(f.inventory()))
        d=json.loads(raw);self.assertEqual((d["repository_count"],d["component_count"],d["selected_inspected_components"],d["selected_inspected_files"]),(38,59,10,8))
        rows=f.inventory(query="NOASSERTION")["components"]
        self.assertEqual([x["repository_id"] for x in rows],["anthropics-rattle","google-anneal"])
        self.assertTrue(all("unresolved_component_terms" in x["review_flags"] and not x["legal_reuse_authorized"] for x in rows))
        nc=f.inventory(query="recorded_noncommercial_expression")["components"]
        self.assertEqual([(x["repository_id"],x["recorded_spdx"]) for x in nc],[("materials-discovery","CC-BY-NC-4.0"),("matmulcatalog","CC-BY-NC-SA-4.0")])
        self.assertFalse(d["project_license_assigned"]);self.assertFalse(d["repo_wide_license_inferred"])
    def test_original_literal_mismatch_retained_and_corrected_separately(self):
        d=f.inventory(query="matmulcatalog")
        row=next(x for x in d["components"] if x["recorded_spdx"]=="CC-BY-4.0")
        markers=[m for r in row["inspection_references"] for c in r["checks"] for m in c["markers"]]
        self.assertIn({"marker":"CC-BY","matched":False},markers)
        self.assertIn({"marker":"CC BY 4.0","matched":True},markers)
        root=next(x for x in d["components"] if x["recorded_spdx"]=="MIT")
        self.assertEqual(root["inspection_references"][0]["source_kind"],"raw_license_file")
    def test_changed_registry_and_synthetic_raw_digest_controls(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);(d/"registry").mkdir()
            for n in ("repositories.json","schema.json"):shutil.copyfile(ROOT/"registry"/n,d/"registry"/n)
            p=d/"registry/repositories.json";p.write_bytes(p.read_bytes()+b" ")
            with self.assertRaisesRegex(ValueError,"pin mismatch"):f.inventory(d)
            raw=b"Test license marker\n";file=d/"0";file.write_bytes(raw)
            row={"cache_file":"0","bytes":len(raw),"sha256":f.digest(raw),"line_count":1,"checks":[{"lines":[1,1],"normalized_lines_sha256":f.digest(raw),"markers":[{"marker":"license","matched":True}]}]}
            with patch.object(f,"sources",return_value=({},{"sources":[row]})):
                self.assertEqual(f.recheck(d)["files_checked"],1)
                file.write_bytes(raw.replace(b"license",b"licence"))
                with self.assertRaisesRegex(ValueError,"raw byte pin"):f.recheck(d)
        # Actual source archive intentionally does not bundle upstream text.
if __name__=="__main__":unittest.main()
