"""Portable consumers must retain registry-local evidence and edge consistency."""
import functools
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLAIM = "claim-exp019-correlations"
VERSIONS = (("0.1", ""), ("0.2", "_v02"), ("0.3", "_v03"))


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


class DossierConsistencyTest(unittest.TestCase):
    def test_public_dossier_local_consistency_all_versions(self):
        def missing_reference(value):
            value["discovery"]["assessment"]["reproduction_evidence_ids"] = ["missing-evidence-id"]

        def flipped_comparison(value):
            value["discovery"]["assessment"]["details"]["comparison_status"] = "ACCEPTED"

        def missing_endpoint(value):
            value["connected_entities"].pop()

        def unrelated_edge(value):
            # Two real endpoints, but their new edge is not incident to the selected claim.
            value["direct_relations"][0]["subject"] = value["connected_entities"][1]["id"]

        def duplicate_evidence(value):
            value["discovery"]["evidence"].append(value["discovery"]["evidence"][0])

        def incompatible_evidence(value):
            wanted = value["discovery"]["assessment"]["reproduction_evidence_ids"][0]
            evidence = next(e for e in value["discovery"]["evidence"] if e["id"] == wanted)
            evidence["type"] = "research_preprint"

        def inconsistent_history(value):
            value["discovery"]["record_status"] = "superseded"

        def duplicate_edge(value):
            value["direct_relations"].append(value["direct_relations"][0])

        def incompatible_edge(value):
            value["direct_relations"][0]["predicate"] = "reports"

        cases = {
            "missing_reproduction_evidence": missing_reference,
            "comparison_status_conflicts_with_edge": flipped_comparison,
            "missing_edge_endpoint": missing_endpoint,
            "nonincident_edge": unrelated_edge,
            "duplicate_evidence_id": duplicate_evidence,
            "incompatible_evidence_type": incompatible_evidence,
            "inconsistent_status_history": inconsistent_history,
            "duplicate_edge_id": duplicate_edge,
            "incompatible_endpoint_types": incompatible_edge,
        }
        for version, suffix in VERSIONS:
            with self.subTest(version=version), tempfile.TemporaryDirectory() as temp:
                root = Path(temp) / "export"
                subprocess.run([sys.executable, "-B", str(ROOT / f"scripts/build_claim_export{suffix}.py"),
                                str(root)], check=True, capture_output=True, timeout=30)
                folder = root / ("v" + version)
                index = folder / "index.json"
                index_raw = index.read_bytes()
                dossier = folder / "claims" / (CLAIM + ".json")
                body = dossier.read_bytes()

                server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(
                    Quiet, directory=str(root)))
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    url = f"http://127.0.0.1:{server.server_port}/v{version}/index.json"

                    def fetch(pin):
                        return subprocess.run([sys.executable, "-B",
                            str(ROOT / f"scripts/fetch_claim_export{suffix}.py"), url,
                            "--index-sha256", pin, "--claim", CLAIM],
                            capture_output=True, timeout=15)

                    real_pin = sha256(index_raw).hexdigest()
                    positive = fetch(real_pin)
                    self.assertEqual(positive.returncode, 0, positive.stderr.decode())
                    self.assertEqual(positive.stdout, body)
                    real = json.loads(body)
                    self.assertEqual(real["discovery"]["assessment"]["details"]["comparison_status"],
                                     "REJECTED")
                    for label, mutate in cases.items():
                        with self.subTest(case=label):
                            changed = json.loads(body)
                            mutate(changed)
                            bad = json.dumps(changed).encode()
                            dossier.write_bytes(bad)
                            modified = json.loads(index_raw)
                            row = next(r for r in modified["claims"] if r["claim_id"] == CLAIM)
                            row.update(sha256=sha256(bad).hexdigest(), size_bytes=len(bad))
                            raw = json.dumps(modified).encode()
                            index.write_bytes(raw)
                            # Match all pins: simulate a newly pinned *malformed* snapshot.
                            # No claim that this bypasses the original independent hash.
                            rejected = fetch(sha256(raw).hexdigest())
                            self.assertNotEqual(rejected.returncode, 0, label)
                            self.assertEqual(rejected.stdout, b"")
                    # An ordinary independently obtained pin still refuses changed bytes.
                    self.assertNotEqual(fetch(real_pin).returncode, 0)
                finally:
                    server.shutdown()
                    thread.join(timeout=5)
                    server.server_close()

    def test_public_dossier_experimental_source_pin_consistency_all_versions(self):
        # Actual public producer outputs, independently repinned after each
        # deliberately inconsistent mutation. Both exact and topic-only rows.
        def remove_pin(value, path):
            value["experimental_source_files"] = [
                row for row in value["experimental_source_files"] if row["path"] != path]

        def exact_evidence(value):
            return value["staged_evidence"]["exact_target"][0]["evidence"]

        def topic_evidence(value):
            return value["staged_evidence"]["topic_only"][0]["evidence"]

        def conflict(value):
            evidence = exact_evidence(value)["source_file_sha256"]
            path = next(iter(evidence))
            evidence[path] = "0" * 64 if evidence[path] != "0" * 64 else "1" * 64

        def missing_digest_pin(value):
            remove_pin(value, next(iter(exact_evidence(value)["source_file_sha256"])))

        def missing_handoff(value):
            remove_pin(value, exact_evidence(value)["handoff"])

        def duplicate_pin(value):
            value["experimental_source_files"].append(dict(value["experimental_source_files"][0]))

        def conflicting_pin(value):
            row = dict(value["experimental_source_files"][0])
            row["sha256"] = "0" * 64 if row["sha256"] != "0" * 64 else "1" * 64
            value["experimental_source_files"].append(row)

        def extra_pin(value):
            value["experimental_source_files"].append({"path": "experiments/no-such-record.json", "sha256": "0"*64})

        def missing_ledger(value):
            remove_pin(value, topic_evidence(value)["ledger"])

        def missing_manifest(value):
            remove_pin(value, topic_evidence(value)["manifest"])

        def missing_local_file(value):
            remove_pin(value, next(iter(topic_evidence(value)["local_files"].values())))

        def missing_evidence(value):
            value["staged_evidence"]["exact_target"][0].pop("evidence")

        cases = {
            CLAIM: (conflict, missing_digest_pin, missing_handoff, duplicate_pin,
                    conflicting_pin, extra_pin, missing_evidence),
            "claim-alphatensor-4x4-f2-rank47": (missing_ledger, missing_manifest, missing_local_file),
        }
        for version, suffix in VERSIONS:
            with self.subTest(version=version), tempfile.TemporaryDirectory() as temp:
                root = Path(temp) / "export"
                subprocess.run([sys.executable, "-B", str(ROOT / f"scripts/build_claim_export{suffix}.py"),
                                str(root)], check=True, capture_output=True, timeout=30)
                folder = root / ("v" + version)
                index = folder / "index.json"
                index_raw = index.read_bytes()
                server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(root)))
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    url = f"http://127.0.0.1:{server.server_port}/v{version}/index.json"
                    def fetch(pin, claim):
                        return subprocess.run([sys.executable, "-B", str(ROOT / f"scripts/fetch_claim_export{suffix}.py"),
                                              url, "--index-sha256", pin, "--claim", claim],
                                              capture_output=True, timeout=15)
                    for claim, mutations in cases.items():
                        dossier = folder / "claims" / (claim + ".json")
                        body = dossier.read_bytes()
                        index.write_bytes(index_raw)
                        positive = fetch(sha256(index_raw).hexdigest(), claim)
                        self.assertEqual(positive.returncode, 0, positive.stderr.decode())
                        self.assertEqual(positive.stdout, body)
                        for mutate in mutations:
                            with self.subTest(claim=claim, mutation=mutate.__name__):
                                value = json.loads(body)
                                mutate(value)
                                bad = json.dumps(value).encode()
                                dossier.write_bytes(bad)
                                modified = json.loads(index_raw)
                                row = next(r for r in modified["claims"] if r["claim_id"] == claim)
                                row.update(sha256=sha256(bad).hexdigest(), size_bytes=len(bad))
                                raw = json.dumps(modified).encode()
                                index.write_bytes(raw)
                                rejected = fetch(sha256(raw).hexdigest(), claim)
                                self.assertNotEqual(rejected.returncode, 0, mutate.__name__)
                                self.assertEqual(rejected.stdout, b"")
                                diagnostic = ({
                                    conflict: b"conflicting dossier experimental source pins",
                                    duplicate_pin: b"duplicate dossier experimental source path",
                                    conflicting_pin: b"duplicate dossier experimental source path",
                                    extra_pin: b"dossier experimental source pins differ from staged references",
                                    missing_evidence: b"dossier staged evidence lacks source metadata",
                                }).get(mutate, b"dossier experimental source reference lacks a pin")
                                self.assertIn(diagnostic, rejected.stderr)
                        dossier.write_bytes(body)
                        index.write_bytes(index_raw)
                finally:
                    server.shutdown()
                    thread.join(timeout=5)
                    server.server_close()

    def test_present_staged_comparison_chain_consistency_all_versions(self):
        # Actual accepted/rejected public records, repinned only after deliberately
        # changing one of the repeated comparison fields. No raw-data replay.
        def staged(value):
            return value["staged_evidence"]["exact_target"][0]

        def comparison(value):
            return staged(value)["evidence"]["comparison"]

        def historical(value):
            return staged(value)["evidence"]["historical_record"]

        def flip(status):
            return "REJECTED" if status == "ACCEPTED" else "ACCEPTED"

        def staged_status(value):
            row = staged(value)
            row["recorded_status"] = flip(row["recorded_status"])

        def comparison_status(value):
            row = comparison(value)
            row["status"] = flip(row["status"])

        def historical_status(value):
            row = historical(value)["verification"]
            row["status"] = flip(row["status"])

        def count_sum(value):
            comparison(value)["expected"] += 1

        def count_boolean(value):
            row = comparison(value)
            row.update(expected=1 if row["status"] == "ACCEPTED" else 2,
                       matched=True, mismatched=0 if row["status"] == "ACCEPTED" else 1)

        def outcome_disagrees(value):
            row = comparison(value)
            if row["status"] == "ACCEPTED":
                row.update(matched=row["expected"]-1, mismatched=1)
            else:
                row.update(matched=row["expected"], mismatched=0)

        def report_digest(value):
            row = comparison(value)
            row["report_sha256"] = "0"*64 if row["report_sha256"] != "0"*64 else "1"*64

        def different_claim(value):
            historical(value)["claim"]["reference"]["value"] = "claim-other-target"

        def missing_historical(value):
            staged(value)["evidence"].pop("historical_record")

        def missing_comparison(value):
            staged(value)["evidence"].pop("comparison")

        mutations = (staged_status, comparison_status, historical_status, count_sum,
                     count_boolean, outcome_disagrees, report_digest, different_claim,
                     missing_historical, missing_comparison)
        claims = (CLAIM, "claim-exp019-qmaps")
        for version, suffix in VERSIONS:
            with self.subTest(version=version), tempfile.TemporaryDirectory() as temp:
                root = Path(temp) / "export"
                subprocess.run([sys.executable, "-B", str(ROOT / f"scripts/build_claim_export{suffix}.py"),
                                str(root)], check=True, capture_output=True, timeout=30)
                folder = root / ("v" + version)
                index = folder / "index.json"
                index_raw = index.read_bytes()
                server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(root)))
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    url = f"http://127.0.0.1:{server.server_port}/v{version}/index.json"
                    def fetch(pin, claim):
                        return subprocess.run([sys.executable, "-B",
                            str(ROOT / f"scripts/fetch_claim_export{suffix}.py"), url,
                            "--index-sha256", pin, "--claim", claim],
                            capture_output=True, timeout=15)
                    for claim in claims:
                        dossier = folder / "claims" / (claim + ".json")
                        body = dossier.read_bytes()
                        positive = fetch(sha256(index_raw).hexdigest(), claim)
                        self.assertEqual(positive.returncode, 0, positive.stderr.decode())
                        self.assertEqual(positive.stdout, body)
                        for mutate in mutations:
                            with self.subTest(claim=claim, mutation=mutate.__name__):
                                value = json.loads(body)
                                mutate(value)
                                bad = json.dumps(value).encode()
                                dossier.write_bytes(bad)
                                modified = json.loads(index_raw)
                                row = next(r for r in modified["claims"] if r["claim_id"] == claim)
                                row.update(sha256=sha256(bad).hexdigest(), size_bytes=len(bad))
                                raw = json.dumps(modified).encode()
                                index.write_bytes(raw)
                                rejected = fetch(sha256(raw).hexdigest(), claim)
                                self.assertNotEqual(rejected.returncode, 0, mutate.__name__)
                                self.assertEqual(rejected.stdout, b"")
                                diagnostic = ({
                                    count_sum: b"dossier staged comparison counts inconsistent",
                                    count_boolean: b"dossier staged comparison counts inconsistent",
                                    outcome_disagrees: b"dossier staged comparison counts contradict verdict",
                                    report_digest: b"dossier staged comparison report pin mismatch",
                                    different_claim: b"dossier staged comparison historical claim mismatch",
                                    missing_historical: b"dossier staged comparison lacks comparison or historical record",
                                    missing_comparison: b"dossier staged comparison lacks comparison or historical record",
                                }).get(mutate, b"dossier staged comparison verdict mismatch")
                                self.assertIn(diagnostic, rejected.stderr)
                        dossier.write_bytes(body)
                        index.write_bytes(index_raw)
                finally:
                    server.shutdown()
                    thread.join(timeout=5)
                    server.server_close()

    def test_present_staged_relation_mirrors_all_versions(self):
        def exact(value):
            return value["staged_evidence"]["exact_target"][0]

        def topic(value):
            return value["staged_evidence"]["topic_only"][0]

        def mirror(value):
            return exact(value)["recorded_relations"]

        def flipped_predicate(value):
            row = next(item["relation"] for item in mirror(value)
                       if item["relation"]["predicate"] in ("supports", "contradicts"))
            row["predicate"] = "supports" if row["predicate"] == "contradicts" else "contradicts"

        def changed_source(value):
            mirror(value)[0]["relation"]["source_urls"] = ["https://example.org/unregistered"]

        def changed_endpoint(value):
            mirror(value)[0]["subject"]["title"] = "A changed endpoint label"

        def reversed_endpoint_copies(value):
            row = mirror(value)[0]
            row["subject"], row["object"] = row["object"], row["subject"]

        def duplicate_edge(value):
            mirror(value).append(mirror(value)[0])

        def missing_edge(value):
            mirror(value).pop()

        def unrelated_edge(value):
            mirror(value)[0]["relation"]["id"] = "rel-unregistered"

        def missing_relation_field(value):
            exact(value).pop("recorded_relations")

        def fabricated_topic_edge(value):
            edge = value["direct_relations"][0]
            entities = {e["id"]: e for e in [value["claim_entity"], *value["connected_entities"]]}
            topic(value)["recorded_relations"] = [{
                "relation": edge, "subject": entities[edge["subject"]],
                "object": entities[edge["object"]]}]

        def missing_topic_field(value):
            topic(value).pop("recorded_relations")

        def negative_control_edge(value):
            fabricated_topic_edge(value)
            rows = value["staged_evidence"]["topic_only"]
            control = next(row for row in rows if row["id"] == "exp020-negative-control")
            control["recorded_relations"] = rows[0]["recorded_relations"]
            rows[0]["recorded_relations"] = []

        exact_mutations = (flipped_predicate, changed_source, changed_endpoint,
                           reversed_endpoint_copies, duplicate_edge, missing_edge,
                           unrelated_edge, missing_relation_field)
        cases = {
            CLAIM: exact_mutations,
            "claim-exp019-qmaps": exact_mutations,
            "claim-alphatensor-4x4-f2-rank47": (fabricated_topic_edge, missing_topic_field,
                                             negative_control_edge),
        }
        def repin(value, claim, index_raw, dossier, index):
            bad = json.dumps(value).encode()
            dossier.write_bytes(bad)
            modified = json.loads(index_raw)
            row = next(r for r in modified["claims"] if r["claim_id"] == claim)
            row.update(sha256=sha256(bad).hexdigest(), size_bytes=len(bad))
            raw = json.dumps(modified).encode()
            index.write_bytes(raw)
            return sha256(raw).hexdigest(), bad

        for version, suffix in VERSIONS:
            with self.subTest(version=version), tempfile.TemporaryDirectory() as temp:
                root = Path(temp) / "export"
                subprocess.run([sys.executable, "-B", str(ROOT / f"scripts/build_claim_export{suffix}.py"),
                                str(root)], check=True, capture_output=True, timeout=30)
                folder = root / ("v" + version)
                index = folder / "index.json"
                index_raw = index.read_bytes()
                server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(root)))
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    url = f"http://127.0.0.1:{server.server_port}/v{version}/index.json"
                    def fetch(pin, claim):
                        return subprocess.run([sys.executable, "-B",
                            str(ROOT / f"scripts/fetch_claim_export{suffix}.py"), url,
                            "--index-sha256", pin, "--claim", claim],
                            capture_output=True, timeout=15)
                    for claim, mutations in cases.items():
                        dossier = folder / "claims" / (claim + ".json")
                        body = dossier.read_bytes()
                        positive = fetch(sha256(index_raw).hexdigest(), claim)
                        self.assertEqual(positive.returncode, 0, positive.stderr.decode())
                        self.assertEqual(positive.stdout, body)
                        if claim in (CLAIM, "claim-exp019-qmaps"):
                            # Relation identity and exact content matter; producer
                            # registry ordering need not equal sorted direct edges.
                            unchanged_graph = json.loads(body)
                            mirror(unchanged_graph).reverse()
                            pin, reordered = repin(unchanged_graph, claim, index_raw, dossier, index)
                            result = fetch(pin, claim)
                            self.assertEqual(result.returncode, 0, result.stderr.decode())
                            self.assertEqual(result.stdout, reordered)
                        for mutate in mutations:
                            with self.subTest(claim=claim, mutation=mutate.__name__):
                                value = json.loads(body)
                                mutate(value)
                                pin, _ = repin(value, claim, index_raw, dossier, index)
                                rejected = fetch(pin, claim)
                                self.assertNotEqual(rejected.returncode, 0, mutate.__name__)
                                self.assertEqual(rejected.stdout, b"")
                                diagnostic = ({
                                    duplicate_edge: b"dossier staged relation mirror duplicate or unknown ID",
                                    unrelated_edge: b"dossier staged relation mirror duplicate or unknown ID",
                                    missing_edge: b"dossier staged relation mirror missing direct edge",
                                    missing_relation_field: b"dossier staged relation mirror shape",
                                    fabricated_topic_edge: b"dossier topic-only staged relation mirror must be empty",
                                    missing_topic_field: b"dossier topic-only staged relation mirror must be empty",
                                    negative_control_edge: b"dossier topic-only staged relation mirror must be empty",
                                }).get(mutate, b"dossier staged relation mirror content differs from direct graph")
                                self.assertIn(diagnostic, rejected.stderr)
                        dossier.write_bytes(body)
                        index.write_bytes(index_raw)
                finally:
                    server.shutdown()
                    thread.join(timeout=5)
                    server.server_close()


if __name__ == "__main__":
    unittest.main()
