"""Portable synthetic AXIOM comparison fixture is never a canonical Library claim."""
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/axiom-exact-synthetic"
sys.path.insert(0, str(ROOT / "scripts"))
import validate_registry

MANIFEST_SHA = "4571f054ca35da3c484553bd28aedf66592cde59457f295c7f10bf7208116597"
REPORT_SHA = "bf2e314cc517bf3dd3a4ce92b8bd3538d79bd646c55a1a20e49634bbf620936c"
RECORD_SHA = "46ca9bc8554c0b678846e121b050f32b65cc6b3a4b151aab9d77c4ba1fbb4329"
COMMIT = "27ed47d1c1fd9e761eb13450ca117a4c4200961d"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON member")
    return result


def decode(raw):
    def invalid(value):
        raise ValueError(f"nonfinite JSON value: {value}")
    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def keyed_bytes(path):
    document = decode(path.read_bytes())
    if set(document) != {"format", "rows"} or document["format"] != "AXIOM-KEYED-BYTES/0.1":
        raise ValueError("wrong fixture projection")
    values = {}
    for row in document["rows"]:
        key, value = row["key"], row["hex"]
        if (set(row) != {"key", "hex"} or not isinstance(key, str) or not key.strip()
                or key in values or re.fullmatch("(?:[0-9a-f]{2})+", value) is None):
            raise ValueError("invalid fixture observation")
        values[key] = bytes.fromhex(value)
    return values


class SyntheticExactIntakeTests(unittest.TestCase):
    def setUp(self):
        self.record = decode((FIXTURE / "replay/record.json").read_bytes())
        self.schema = validate_registry.load("verification-record.schema.json")
        self.registry = validate_registry.load("verification-records.json")
        self.entities = validate_registry.load("entities.json")["entities"]

    def test_independent_portable_exact_replay_and_schema(self):
        manifest = (FIXTURE / "fixture-digests.json").read_bytes()
        self.assertEqual(digest(manifest), MANIFEST_SHA)
        index = decode(manifest)
        self.assertEqual(set(index["artifact_sha256"]), {
            "candidate.json", "expected-keys.json", "reference.json", "replay-summary.json",
            "replay/record.json", "replay/report.json", "run-summary.json", "statement.txt",
        })
        for name, sha in index["artifact_sha256"].items():
            self.assertEqual(digest((FIXTURE / name).read_bytes()), sha)
        left = keyed_bytes(FIXTURE / "reference.json")
        right = keyed_bytes(FIXTURE / "candidate.json")
        expected = decode((FIXTURE / "expected-keys.json").read_bytes())
        self.assertEqual(expected, {"format": "AXIOM-EXPECTED-KEYS/0.1", "keys": ["sample:a", "sample:b"]})
        self.assertEqual(left.keys(), set(expected["keys"]))
        self.assertEqual(right.keys(), set(expected["keys"]))
        differing = sorted(k for k in left if left[k] != right[k])
        self.assertEqual(differing, ["sample:b"])
        report = {"format": "AXIOM-EXACT-PAIRS/0.1", "expected_count": 2,
                  "matched": 1, "mismatched": 1, "first_difference": differing[0],
                  "status": "REJECTED",
                  "projection_sha256": {name: digest(canonical({k: v.hex() for k,v in values.items()}))
                                        for name, values in (("reference", left), ("candidate", right))}}
        raw_report = (FIXTURE / "replay/report.json").read_bytes()
        self.assertEqual(canonical(report), raw_report)
        self.assertEqual(digest(raw_report), REPORT_SHA)
        self.assertEqual(digest((FIXTURE / "replay/record.json").read_bytes()), RECORD_SHA)
        Draft202012Validator(self.schema, format_checker=FormatChecker()).validate(self.record)
        self.assertEqual(self.record["claim"]["reference"], {"kind": "axiom_claim", "value": "exact-fixture"})
        self.assertEqual(self.record["claim"]["statement_digest"], digest((FIXTURE / "statement.txt").read_bytes()))
        self.assertEqual(self.record["provenance"]["source_commit"], COMMIT)
        verification = self.record["verification"]
        self.assertEqual(verification["status"], report["status"])
        self.assertEqual(verification["report"]["sha256"], REPORT_SHA)
        self.assertEqual({s["role"]:s["sha256"] for s in verification["subject"]},
                         {key:digest((FIXTURE / (key + ".json")).read_bytes()) for key in ("reference", "candidate")})
        self.assertEqual({c["path"]:c["sha256"] for c in verification["configuration"]}["expected-keys.json"],
                         digest((FIXTURE / "expected-keys.json").read_bytes()))
        record_fields = {key:value for key,value in self.record.items() if key != "record_id"}
        self.assertEqual(self.record["record_id"], "cvr:exact:" + digest(canonical(record_fields)))
        self.assertEqual([], validate_registry.verification_record_errors(
            dict(self.registry, verification_records=[self.record]), self.schema, self.entities))

    def test_canonical_main_rejects_non_library_reference_without_writing(self):
        before = (ROOT / "registry/verification-records.json").read_bytes()
        load = validate_registry.load
        for kind, value in [("axiom_claim", "exact-fixture"), ("uri", "https://example.org/fixture")]:
            with self.subTest(kind=kind):
                record = json.loads(json.dumps(self.record))
                record["claim"]["reference"] = {"kind": kind, "value": value}
                record.pop("record_id")
                record["record_id"] = "cvr:exact:" + digest(canonical(record))
                candidate = dict(self.registry, verification_records=[record])
                # Portable schema must still accept non-Library reference kinds.
                Draft202012Validator(self.schema).validate(record)
                def in_memory(name):
                    return candidate if name == "verification-records.json" else load(name)
                with patch.object(validate_registry, "load", side_effect=in_memory), redirect_stdout(io.StringIO()):
                    with self.assertRaisesRegex(ValueError, "canonical.*Library claim"):
                        validate_registry.main()
        self.assertEqual((ROOT / "registry/verification-records.json").read_bytes(), before)

    def test_strict_gate_allows_existing_claim_identity_without_attesting_truth(self):
        record = json.loads(json.dumps(self.record))
        record["claim"]["reference"] = {"kind": "library_entity", "value": "test-scoped-claim"}
        record.pop("record_id")
        record["record_id"] = "cvr:exact:" + digest(canonical(record))
        synthetic = dict(self.registry, verification_records=[record])
        missing = validate_registry.verification_record_errors(
            synthetic, self.schema, [], require_library_claim=True)
        self.assertIn("must resolve to an existing claim entity", " ".join(missing))
        self.assertEqual([], validate_registry.verification_record_errors(
            synthetic, self.schema, [{"id": "test-scoped-claim", "type": "claim"}],
            require_library_claim=True))

    def test_canonical_relabelled_exact_pairs_blocked_despite_existing_claim(self):
        before = (ROOT / "registry/verification-records.json").read_bytes()
        load = validate_registry.load
        for disguise in ("unchanged", "renamed", "lean-name", "lean-method-id"):
            with self.subTest(disguise=disguise):
                record = json.loads(json.dumps(self.record))
                record["claim"]["reference"] = {
                    "kind": "library_entity", "value": "claim-alphatensor-4x4-f2-rank47"}
                if disguise == "renamed":
                    record["verification"]["backend"]["name"] = "Unreviewed comparison engine"
                elif disguise in ("lean-name", "lean-method-id"):
                    record["verification"]["backend"]["name"] = "Lean Lake comparator"
                record.pop("record_id")
                record["record_id"] = ("cvr:renamed:" if disguise == "renamed" else "cvr:exact:") + digest(canonical(record))
                if disguise == "lean-method-id":
                    record["verification"]["method"] = "formal_proof"
                    record["record_id"] = "cvr:lean:" + record["verification"]["report"]["sha256"]
                candidate = dict(self.registry, verification_records=[record])
                # Portability and syntactic identity are necessary, not canonical admission.
                Draft202012Validator(self.schema).validate(record)
                self.assertEqual([], validate_registry.verification_record_errors(
                    candidate, self.schema, self.entities, require_library_claim=True))
                def in_memory(name):
                    return candidate if name == "verification-records.json" else load(name)
                with patch.object(validate_registry, "load", side_effect=in_memory), redirect_stdout(io.StringIO()):
                    with self.assertRaisesRegex(ValueError, "canonical.*reviewed|no reviewed Lean binding"):
                        validate_registry.main()
        self.assertEqual((ROOT / "registry/verification-records.json").read_bytes(), before)

    def test_existing_lean_admission_path_preserves_exact_binding_checks(self):
        exp = ROOT / "experiments/exp020-lean"
        record = decode((exp / "evidence/50598855042/coefficient/record.json").read_bytes())
        bindings = decode((exp / "registry/lean-bindings.json").read_bytes())
        # Experiment-local binding is used here as a positive policy fixture;
        # it is never promoted into the canonical binding registry.
        validate_registry.check_canonical_admission(record, bindings)
        with self.assertRaisesRegex(ValueError, "no reviewed Lean binding"):
            validate_registry.check_canonical_admission(record, {})
        record["claim"]["statement_digest"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "reviewed statement"):
            validate_registry.check_canonical_admission(record, bindings)
