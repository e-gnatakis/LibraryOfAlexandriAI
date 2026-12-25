"""Offline cross-checks, independent of the installed AXIOM package."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import replay_exp019 as replay
import replay_exp019_bound_keys as bound
import search_registry
import validate_registry


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.audit = json.loads(replay.ARCHIVE.read_bytes(), object_pairs_hook=replay.unique)

    def test_scoped_outcomes_and_registry_links(self):
        replay.verify(self.audit)
        records = {d["id"]: d for d in replay.load("discoveries.json")["discoveries"]}
        relations = replay.load("relations.json")["relations"]
        for mode, status in (("qmaps", "ACCEPTED"), ("correlations", "REJECTED")):
            item = records["exp019-" + mode]
            check = self.audit["checks"][mode]
            self.assertEqual(item["claim"], replay.TARGETS[mode][0])
            self.assertEqual(status, check["report"]["status"])
            self.assertEqual(item["assessment"]["details"]["comparison_status"], status)
            self.assertIn(item["evidence"][0]["locator"]["exact"], replay.ARCHIVE.read_text())
            self.assertTrue(any(r["subject"] == "artifact-exp019-replay"
                                and r["object"] == "claim-" + item["id"]
                                and item["evidence"][0]["url"] in r["source_urls"]
                                and r["predicate"] == ("supports" if status == "ACCEPTED" else "contradicts")
                                for r in relations))

    def test_recalculate_from_both_preserved_members(self):
        baseline, repeat = [json.loads(data, object_pairs_hook=replay.unique)
                            for data in replay.preserved()]
        result = replay.legacy.compare_results(baseline, repeat)
        self.assertEqual(replay.canonical(result), replay.canonical(self.audit["comparison"]))
        self.assertEqual(result["counts"]["primary_exceedance_flags_exact"], 100)
        self.assertEqual(result["counts"]["source_sha256_exact"], 200)
        for mode, expected in (("qmaps", 0), ("correlations", 24890)):
            a, b = [dict(replay.observations(d, mode)) for d in (baseline, repeat)]
            self.assertEqual(len(a), replay.TARGETS[mode][1])
            self.assertEqual(a.keys(), b.keys())
            mismatches = sorted(k for k in a if a[k] != b[k])
            self.assertEqual(len(mismatches), expected)
            report = self.audit["checks"][mode]["report"]
            self.assertEqual(report["mismatched"], expected)
            self.assertEqual(report["first_difference"], mismatches[0] if mismatches else None)
            for role, values in (("reference", a), ("candidate", b)):
                payload = replay.canonical({k: v.hex() for k, v in values.items()})
                self.assertEqual(report["projection_sha256"][role], replay.digest(payload))

    def test_tampering_with_record_or_report_fails(self):
        for key in ("record", "report"):
            audit = json.loads(replay.ARCHIVE.read_bytes())
            part = audit["checks"]["correlations"][key]
            if key == "record":
                part = part["verification"]
            part["status"] = "ACCEPTED"
            with self.assertRaises(ValueError):
                replay.verify(audit)

    def test_binding_survives_rehashed_forgery(self):
        record = self.audit["checks"]["qmaps"]["record"]
        record["claim"]["reference"]["value"] = "claim-exp019-correlations"
        del record["record_id"]
        record["record_id"] = "cvr:exact:" + replay.digest(replay.canonical(record))
        with self.assertRaisesRegex(ValueError, "mismatch"):
            replay.verify(self.audit)

    def test_wrong_archive_rejected_before_unpack(self):
        with self.assertRaisesRegex(ValueError, "unexpected archive"):
            replay.read_source(replay.ARCHIVE, replay.INPUTS[0])


    def test_bound_key_handoff_matches_independent_projection_pins(self):
        index = json.loads(bound.INDEX.read_bytes(), object_pairs_hook=replay.unique)
        artifacts = bound.prepare(index)
        self.assertEqual(len(artifacts), 8)
        self.assertEqual({name: replay.digest(data) for name, data in artifacts.items()},
                         index["projected_artifact_sha256"])
        for mode, count in (("qmaps", 18400), ("correlations", 27600)):
            manifest = artifacts[f"{mode}/expected-keys.json"]
            self.assertEqual(len(json.loads(manifest)["keys"]), count)
            self.assertEqual(replay.digest(manifest), index["comparisons"][mode]["expected_keys_sha256"])

    def test_bound_key_design_cannot_be_substituted(self):
        index = json.loads(bound.INDEX.read_bytes(), object_pairs_hook=replay.unique)
        lock, starts, windows = bound.frozen_windows()
        windows[-1] = "exp018-substituted-control"
        with patch.object(bound, "frozen_windows", return_value=(lock, starts, windows)):
            with self.assertRaisesRegex(ValueError, "independently frozen sample"):
                bound.prepare(index)


class ImpactTests(unittest.TestCase):
    def setUp(self):
        self.data = search_registry.load_registries()

    def errors(self):
        return validate_registry.cross_collection_errors(
            *({key: self.data[key]} for key in ("repositories", "entities", "relations", "discoveries")))

    def test_impact_follows_only_recorded_dependencies(self):
        for source in ("baseline", "independent"):
            affected = search_registry.review_impact(self.data, "artifact-exp019-" + source)
            self.assertEqual({i["claim"] for i in affected},
                             {"claim-exp019-qmaps", "claim-exp019-correlations"})
            self.assertTrue(all(i["action"] == "reassess" and i["trail"][0]["source_urls"]
                                for i in affected))
        self.assertEqual(search_registry.review_impact(self.data, "artifact-exp019-replay"), [])
        with self.assertRaises(ValueError):
            search_registry.review_impact(self.data, "missing")

    def test_transitive_review_and_cycle_detection(self):
        a, b, c = ("claim-exp019-qmaps", "claim-exp019-correlations", "claim-alphatensor-4x4-f2-rank47")
        def edge(u, v):
            self.data["relations"].append(dict(id=u+v, subject=u, object=v, predicate="depends_on",
                                               source_urls=["https://example.org"], basis="test"))
        edge(a, b)
        edge(b, c)
        self.assertFalse(self.errors())
        results = search_registry.review_impact(self.data, c)
        self.assertEqual([len(x["trail"]) for x in results], [1, 2])
        edge(c, a)
        self.assertTrue(any("circular" in e for e in self.errors()))
        self.assertEqual(len(search_registry.review_impact(self.data, c)), 2)

    def test_wrong_direction_or_unrelated_edge_cannot_support_a_comparison(self):
        edge = next(r for r in self.data["relations"] if r["predicate"] == "contradicts")
        edge["predicate"] = "supports"
        self.assertTrue(any("matching evidence" in e for e in self.errors()))
