"""Actual local product journey acceptance using current records, not synthetic fixtures."""
import json,shutil,tempfile,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import search_registry as s
import source_impact as impact
import claim_comparison as compare
from query_graph import load_graph
class MVPAcceptance(unittest.TestCase):
    def test_real_title_and_arxiv_search_resolve_claim(self):
        data=s.load_registries()
        for value in ("A 48-multiplication algorithm","2506.13131"):
            ids={r["id"] for r in s.search_records(data,value)}
            self.assertIn("alphaevolve-4x4-complex-matmul-48",ids)
    def test_real_alphafold_primary_and_independent_assessment_distinct(self):
        data=s.load_registries();r=s.find_record(data,"alphafold2-casp14-structure-accuracy")["record"]
        sources={e["id"]:e for e in r["evidence"]}
        self.assertEqual(sources["ev-af2-nature-2021"]["type"],"primary_peer_reviewed_paper")
        self.assertEqual(sources["ev-af2-casp14-assessment"]["type"],"independent_assessment_report")
        self.assertNotEqual(sources["ev-af2-nature-2021"]["url"],sources["ev-af2-casp14-assessment"]["url"])
        self.assertIn("not a universal guarantee",r["scope"]);self.assertEqual(r["assessment"]["independent_reproduction"],"not_performed")
    def test_actual_scope_relationship_and_missingness_not_rejected(self):
        d=impact.snapshot();r=impact.query(d,"entity","artifact-exp019-replay",1)
        self.assertEqual({e["predicate"] for e in r["relations"]},{"supports","contradicts"})
        self.assertTrue(all(e["basis"] and e["source_urls"] for e in r["relations"]))
        c=compare.compare(compare.snapshot(),["alphaevolve-4x4-complex-matmul-48","exp019-correlations"])
        self.assertEqual(c["claims"][0]["discovery"]["assessment"]["formal_verification"],"not_assessed")
        self.assertEqual(c["claims"][1]["staged_exact_target"][0]["recorded_status"],"REJECTED")
        self.assertTrue(all(row["discovery"]["scope"] and row["discovery"]["limitations"] for row in c["claims"]))
    def test_invalid_json_duplicate_or_dangling_graph_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            for name in ("schema.json","entities.json","relations.json"):shutil.copyfile(ROOT/"registry"/name,d/name)
            p=d/"relations.json";raw=p.read_bytes()
            p.write_text("{broken")
            with self.assertRaises((ValueError,TypeError)):load_graph(d)
            for change in (lambda rows:rows.append(rows[0]),lambda rows:rows[0].update(object="missing-entity")):
                doc=json.loads(raw);change(doc["relations"]);p.write_text(json.dumps(doc))
                with self.assertRaises(ValueError):load_graph(d)
if __name__=="__main__":unittest.main()
