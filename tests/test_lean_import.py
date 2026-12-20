"""Offline checks for Library staging. The in-memory reports are synthetic."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from import_lean_record import decode, stage
from lean_reports import report_for


def sha(data):
    return hashlib.sha256(data).hexdigest()


class LeanImportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.registry = Path(tmp.name)
        self.project = self.registry / "project"
        self.project.mkdir()
        toolchain = "leanprover/lean4:v4.37.0"
        settings = dict(challenge_module="Challenge", solution_module="Solution",
                        theorem_names=["t"], permitted_axioms=[])
        files = {
            "Challenge.lean": "theorem t : True := by sorry",
            "Solution.lean": "theorem t : True := by trivial",
            "lean-toolchain": toolchain, "lakefile.toml": 'name = "Fixture"',
            "lake-manifest.json": "{}", "comparator.json": json.dumps(settings),
        }
        manifest, sources, configs = [], [], []
        for name, value in sorted(files.items()):
            data = value.encode()
            (self.project / name).write_bytes(data)
            item = dict(path=name, sha256=sha(data))
            manifest.append(dict(item, bytes=len(data)))
            if name.endswith(".lean"):
                sources.append(dict(item, role=Path(name).stem.lower()))
            else:
                configs.append(item)
        config = dict(settings, path="comparator.json", sha256=sha(files["comparator.json"].encode()))
        for source in sources:
            for field in ("path", "sha256"):
                config[source["role"] + "_source_" + field] = source[field]
        stamp = "2026-01-01T00:00:00Z"
        sandbox = "Lake comparator bubblewrap sandbox"
        execution = dict(timeout_seconds=30, elapsed_seconds=1, exit_code=0)
        run = dict(format="AXIOM-LEAN-COMPARATOR-RESULT/0.1", backend="Lean Lake comparator",
                   backend_version=toolchain, toolchain=toolchain, mode="paranoid",
                   started_at=stamp, completed_at=stamp, status="ACCEPTED", **execution,
                   claim_outcome=None, axiom_outcome=None, error=None, stdout_truncated=False,
                   command=["lake", "comparator", "--paranoid", "--json"],
                   sandbox=dict(required=True, available=True, mechanism=sandbox),
                   comparator_config=config, comparator_report=report_for(settings),
                   project_source_manifest=manifest, lake_manifest_sha256=sha(b"{}"),
                   project_source_manifest_sha256=sha(json.dumps(
                       manifest, sort_keys=True, separators=(",", ":")).encode()),
                   limitations=["Synthetic test only."])
        self.raw = json.dumps(run).encode()
        self.record = dict(
            format="AXIOM-VERIFICATION-RECORD/0.1", record_id="cvr:lean:" + sha(self.raw),
            created_at=stamp, limitations=run["limitations"],
            provenance=dict(producer="AXIOM", producer_version="0.1.0"),
            claim=dict(reference=dict(kind="library_entity", value="claim-test"),
                       statement_digest=sources[0]["sha256"]),
            verification=dict(
                method="formal_proof", status="ACCEPTED", started_at=stamp, completed_at=stamp,
                backend=dict(name=run["backend"], version=toolchain),
                execution=dict(execution, sandbox=sandbox), subject=sources, configuration=configs,
                report=dict(media_type="application/json", sha256=sha(self.raw))))
        self.write("entities", {"entities": [{"id": "claim-test", "type": "claim"},
                                             {"id": "other", "type": "claim"}]})
        self.write("lean-bindings", {"claim-test": dict(statement_digest=sources[0]["sha256"],
                                                       config_sha256=[config["sha256"]])})
        self.write("verification-records", dict(schema_version="0.1", last_updated="2026-01-01",
                                                verification_records=[]))

    def write(self, name, data):
        (self.registry / (name + ".json")).write_text(json.dumps(data))

    def candidate(self):
        return stage(self.record, self.raw, self.project, self.registry)

    def test_read_only_staging_and_duplicate_prevention(self):
        result = self.candidate()
        self.assertEqual(result["verification_records"], [self.record])
        self.assertEqual(self.candidate(), result)
        self.write("verification-records", result)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.candidate()

    def test_rejects_relabelled_claim_even_when_entity_exists(self):
        self.record["claim"]["reference"]["value"] = "other"
        with self.assertRaisesRegex(ValueError, "binding"):
            self.candidate()

    def test_rejects_altered_digest_or_status(self):
        for obj, key, bad in (
            (self.record["claim"], "statement_digest", "1" * 64),
            (self.record["verification"], "status", "REJECTED"),
            (self.record["verification"], "configuration", []),
            (self.record["verification"]["subject"][1], "path", "../Solution.lean"),
            (self.record, "created_at", "2026-01-01T00:00:00"),
        ):
            original = obj[key]
            obj[key] = bad
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.candidate()
            obj[key] = original

    def test_refuses_changed_report_or_project(self):
        with self.assertRaisesRegex(ValueError, "report bytes"):
            stage(self.record, self.raw + b" ", self.project, self.registry)
        (self.project / "Solution.lean").write_text("-- changed")
        with self.assertRaisesRegex(ValueError, "manifest"):
            self.candidate()

    def test_external_checker_failure_cannot_be_imported_as_rejection(self):
        run = decode(self.raw)
        run.update(exit_code=1, status="REJECTED", comparator_report={
            "judgement": "failure", "report": {
                "check_axioms": {"judgement": "success"},
                "compare_statements": {"judgement": "success"},
                "kernel_reports": {"nanoda": {"judgement": "failure"}},
            },
        })
        self.raw = json.dumps(run).encode()
        self.record["record_id"] = "cvr:lean:" + sha(self.raw)
        verification = self.record["verification"]
        verification["status"] = "REJECTED"
        verification["execution"]["exit_code"] = 1
        verification["report"]["sha256"] = sha(self.raw)
        with self.assertRaisesRegex(ValueError, "inconsistent comparator judgement"):
            self.candidate()

    def test_incomplete_or_relabelled_comparator_cannot_pass_even_after_rehash(self):
        for fault in ("summary", "empty", "missing", "extra", "skipped", "axioms",
                      "config", "preparation", "sandbox", "version", "statement"):
            run = decode(self.raw)
            result = run["comparator_report"]
            stages = result["report"]
            kernels = stages["kernel_reports"]
            mutations = {
                "summary": lambda: run.update(comparator_report={"judgement": "accepted"}),
                "empty": kernels.clear,
                "missing": lambda: kernels.pop("nanoda"),
                "extra": lambda: kernels.update(other={"judgement": "success"}),
                "skipped": lambda: kernels["nanoda"].update(judgement="skipped"),
                "axioms": lambda: stages.pop("check_axioms"),
                "statement": lambda: stages.pop("compare_statements"),
                "config": lambda: stages["config"].update(theorem_names=["other"]),
                "preparation": lambda: stages["export_solution"].update(judgement="failure"),
                "sandbox": lambda: result.update(sandboxed=False),
                "version": lambda: result.update(version="unknown"),
            }
            mutations[fault]()
            raw = json.dumps(run).encode()
            self.record["record_id"] = "cvr:lean:" + sha(raw)
            self.record["verification"]["report"]["sha256"] = sha(raw)
            with self.subTest(fault=fault), self.assertRaisesRegex(ValueError, "judgement"):
                stage(self.record, raw, self.project, self.registry)

    def test_rejects_duplicate_keys(self):
        with self.assertRaises(ValueError):
            decode(b'{"status":"ACCEPTED", "status":"REJECTED"}')
