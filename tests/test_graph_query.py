import json
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from query_graph import load_graph,paths,query,SOURCES

REG=ROOT/"registry"
PALMER=("artifact-palmer-penguins-report","dataset-palmer-penguins-raw")
CLI=ROOT/"scripts/query_graph.py"

class GraphQueryTest(unittest.TestCase):
    def test_real_palmer_path_exact_original_edges_and_pins(self):
        result=query(REG,*PALMER,("supports","depends_on","contains"))
        self.assertEqual(result["status"],"found")
        self.assertTrue(result["complete_within_bounds"])
        self.assertEqual(result["source_sha256"],{n:sha256((REG/n).read_bytes()).hexdigest() for n in SOURCES})
        self.assertEqual(len(result["paths"]),1)
        path=result["paths"][0]
        self.assertEqual(path["hops"],3)
        registered={e["id"]:e for e in json.loads((REG/"relations.json").read_bytes())["relations"]}
        self.assertEqual(path["relations"],[registered[n] for n in ("rel-palmer-report-supports-claim",
            "rel-palmer-claim-depends-on-inputs","rel-palmer-snapshot-contains-dataset")])
        self.assertEqual([x["id"] for x in path["nodes"]],[PALMER[0],"claim-palmer-penguin-sample-body-mass",
            "artifact-palmer-penguins-pinned",PALMER[1]])
        for flag in ("relation_inference_performed","causal_inference_performed","scientific_truth_established","canonical_promotion_authorized"):
            self.assertIs(result[flag],False)

    def test_real_conflicting_comparison_targets_are_not_conflated(self):
        a=query(REG,"artifact-exp019-replay","claim-exp019-qmaps",("supports",))
        b=query(REG,"artifact-exp019-replay","claim-exp019-correlations",("contradicts",))
        self.assertEqual(a["paths"][0]["relations"][0]["predicate"],"supports")
        self.assertEqual(b["paths"][0]["relations"][0]["predicate"],"contradicts")
        self.assertEqual(query(REG,"artifact-exp019-replay","claim-exp019-qmaps",("contradicts",))["status"],"no_path_within_filters")
        self.assertIn("numerical cause remains unresolved",b["paths"][0]["relations"][0]["notes"])
        self.assertIs(b["scientific_truth_established"],False)

    def test_real_alpha_tensor_narrow_relation_path_retains_each_predicate(self):
        r=query(REG,"paper-wu-peng-binary-matmul-lower-bounds-2026","claim-alphatensor-4x4-f2-rank47")
        self.assertEqual([x["predicate"] for x in r["paths"][0]["relations"]],
                         ["proves_lower_bound_for","constrains_lower_side_of_interval_for"])
        self.assertEqual(r["paths"][0]["hops"],2)

    def test_reverse_missing_filter_depth_and_exact_id(self):
        for args in ((*PALMER[::-1],),(*PALMER,("supports",)),(*PALMER,(),2)):
            r=query(REG,*args)
            self.assertEqual(r["status"],"no_path_within_filters")
            self.assertTrue(r["complete_within_bounds"])
        self.assertEqual(query(REG,PALMER[0],PALMER[0])["paths"][0]["relations"],[])
        with self.assertRaisesRegex(ValueError,"unknown exact entity"):
            query(REG,"palmer-penguin-sample-body-mass",PALMER[1])
        with self.assertRaisesRegex(ValueError,"unknown relation predicate"):
            query(REG,*PALMER,("invented",))
        with self.assertRaisesRegex(ValueError,"query bound"):
            query(REG,*PALMER,max_hops=7)

    def test_deterministic_alternatives_cycles_and_truncation(self):
        # Synthetic graph tests algorithm, not claimed research evidence.
        nodes={n:{"id":n} for n in ("a","b","c","d")}
        def edge(i,s,o):return {"id":i,"subject":s,"object":o,"predicate":"depends_on"}
        edges=[edge("z","a","b"),edge("a","a","c"),edge("b","c","d"),edge("c","b","d"),edge("d","b","a")]
        r=paths(nodes,edges,"a","d")
        self.assertEqual([[n["id"] for n in p["nodes"]] for p in r["paths"]],[["a","c","d"],["a","b","d"]])
        self.assertEqual(r,paths(nodes,list(reversed(edges)),"a","d"))
        short=paths(nodes,edges,"a","d",max_paths=1)
        self.assertEqual(short["status"],"truncated")
        self.assertEqual(short["truncation_reason"],"path_limit")
        self.assertEqual(len(short["paths"]),1)
        budget=paths(nodes,edges,"a","d",max_expansions=1)
        self.assertEqual(budget["status"],"truncated")
        self.assertEqual(budget["truncation_reason"],"expansion_limit")
        self.assertEqual(budget["expansions"],1)
        self.assertFalse(budget["complete_within_bounds"])
        self.assertEqual(paths(nodes,edges,"a","b",max_paths=1)["status"],"found")

    def test_malformed_and_repinned_graph_sources_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp)
            for name in SOURCES:shutil.copy(REG/name,directory/name)
            p=directory/"relations.json"
            original=p.read_bytes()
            pins={n:sha256((directory/n).read_bytes()).hexdigest() for n in SOURCES}
            self.assertTrue(query(directory,*PALMER,expected=pins)["trusted_expected_pins_checked"])
            def changed(transform,marker):
                doc=json.loads(original);transform(doc)
                p.write_text(json.dumps(doc))
                with self.assertRaisesRegex(ValueError,"trusted graph source digest mismatch"):
                    query(directory,*PALMER,expected=pins)
                repinned={n:sha256((directory/n).read_bytes()).hexdigest() for n in SOURCES}
                with self.assertRaisesRegex(ValueError,marker):
                    query(directory,*PALMER,expected=repinned)
            changed(lambda d:d["relations"][0].update(object="nonexistent"),"endpoint absent")
            changed(lambda d:d["relations"][0].update(predicate="contains"),"predicate/endpoint")
            changed(lambda d:d["relations"].append(d["relations"][0]),"duplicate relation")
            changed(lambda d:d["relations"][0].update(source_urls=[]),"relations at")
            changed(lambda d:d["relations"][0].update(source_urls=["ftp://example.com/data"]),"HTTP")

    def test_cli_json_human_and_trusted_expected_pins(self):
        pins={n:sha256((REG/n).read_bytes()).hexdigest() for n in SOURCES}
        base=[sys.executable,"-B",str(CLI),*PALMER]
        args=[x for n,pin in pins.items() for x in ("--expect",n+"="+pin)]
        result=subprocess.run(base+args+["--json"],capture_output=True,check=True)
        self.assertTrue(json.loads(result.stdout)["trusted_expected_pins_checked"])
        human=subprocess.run(base,capture_output=True,check=True)
        self.assertIn(b"Basis: exact_descriptive_arithmetic",human.stdout)
        self.assertIn(b"Source: https://",human.stdout)
        bad=subprocess.run(base+["--expect","entities.json="+"0"*64,"--json"],capture_output=True)
        self.assertEqual(bad.returncode,2)
        self.assertEqual(bad.stdout,b"")

if __name__=="__main__":unittest.main()
