#!/usr/bin/env python3
"""Produce one fixed public reference packet; no replay, network, or writes."""
import base64
import hashlib
import json
import sys

import candidate_intake as intake
from candidate_report_references import references
from inspect_evidence import ROOT, checked, require
from jsonschema import ValidationError

CANDIDATE = "alpoge-n0-planar-distortion-01"
REPORT_PATH = "examples/manual-bibliography/alpoge-n0-planar-obstruction-report.json"
REFERENCE_SHA = "80c6c43d19e32520c9af82c727d4ee181f325883e072d6d5504b8ea18a85adfd"
REPORT_SHA = "4950e201dd7ba93a5f64ce119da602c6af7d998ee5d6536d909a1318c8670983"
MANIFEST_SHA = "5f113e057a12fa700b38ed4f350703c8e95f03f9b30fe908b031a4a082b672cf"
ENVELOPE_SHA = "24912446852484b1a34c81ffbbc986d5288d29ed0460659eeb0f946a0950b49c"


def encoded(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def packet(reference, report):
    """Fixed known public bytes only; caller cannot select a source or repin."""
    artifacts, supplied = [], []
    for role, raw, expected, size in (
        ("library-reference", reference, REFERENCE_SHA, 3832),
        ("archived-report", report, REPORT_SHA, 6575),
    ):
        require(type(raw) is bytes and len(raw) == size and digest(raw) == expected,
                "fixed public payload differs")
        cid = {"algorithm": "sha256", "digest": expected, "size_bytes": size}
        artifacts.append({"kind": "local-artifact", "role": role, "content_id": cid})
        supplied.append({"role": role, "content_id": cid, "raw_base64": base64.b64encode(raw).decode("ascii")})
    manifest = encoded({"profile": "NOEMA-LOCAL-ARTIFACT-SIDECAR/0.1", "task_id": "public-library-report-reference-017", "artifacts": artifacts})
    require(len(manifest) == 473 and digest(manifest) == MANIFEST_SHA, "fixed manifest differs")
    envelope = encoded({"manifest_base64": base64.b64encode(manifest).decode("ascii"), "supplied": supplied})
    require(len(envelope) == 14896 and digest(envelope) == ENVELOPE_SHA, "fixed envelope differs")
    return envelope


def produce(root=ROOT):
    return packet(intake.encode(references(CANDIDATE, root)), checked(root, REPORT_PATH, REPORT_SHA))


def main():
    if len(sys.argv) != 1:
        sys.exit("Fixed public packet takes no arguments.")
    try:
        sys.stdout.buffer.write(produce())
    except (ValueError, KeyError, TypeError, OSError, ValidationError, RecursionError):
        sys.exit("Fixed public packet refused: pinned public data differs.")


if __name__ == "__main__":
    main()
