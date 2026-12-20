"""Run EXP-020-C and optional D/E/F checks in fresh projects."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from check_exp020_lean import CLAIM, EXPERIMENT, PROJECT, audit, module, text_rows
from import_lean_record import PARANOID_KERNELS, stage
import exp020_packed as packed
import exp020_basis as basis
import exp020_bilinear as bilinear

GENERATORS = {"packed": packed, "basis": basis, "bilinear": bilinear}


def check_dependencies(output, theorem, uses_xor):
    # The coefficient and its negative control remain axiom-free. The D/E
    # proofs may inherit only the two dependencies of Lean's own Nat.xor.
    lines = output.decode().splitlines()
    if not uses_xor:
        if f"'{theorem}' does not depend on any axioms" not in lines:
            raise ValueError("the coefficient proof must be axiom-free")
        return
    for name in ("Nat.xor", theorem):
        prefix = f"'{name}' depends on axioms: ["
        declarations = [line[len(prefix):-1] for line in lines
                        if line.startswith(prefix) and line.endswith("]")]
        expected = {"propext", "Classical.choice"}
        # F uses the standard quotient principle in addition to the D/E dependencies.
        if name == bilinear.THEOREM:
            expected.add("Quot.sound")
        if len(declarations) != 1 or set(declarations[0].split(", ")) != expected:
            raise ValueError(f"unexpected dependency set for {name}")


def prepare_project(work, mode):
    """Rebuild the exact inputs for execution or offline archive validation."""
    if mode not in ("coefficient", "control", *GENERATORS):
        raise ValueError(f"unknown experiment mode {mode}")
    project = shutil.copytree(PROJECT, work / "project", ignore=shutil.ignore_patterns(".lake"))
    if mode in GENERATORS:
        challenge, solution, config, audit_report = GENERATORS[mode].reconstruct()
        (project / "Challenge.lean").write_bytes(challenge)
        (project / "Solution.lean").write_bytes(solution)
        (project / "comparator.json").write_bytes(config)
        return project, audit_report
    elif mode == "control":
        # A true theorem about a different sum. Compile it before testing rejection.
        rows = text_rows()
        if rows[21] != (1, 1, 1):
            raise ValueError("term 21 must be active")
        rows[21] = (1, 1, 0)
        (project / "Solution.lean").write_bytes(module(rows, "rfl", target=1))
    return project, None


def execute(work, evidence, revision, mode):
    claim, registry = CLAIM, EXPERIMENT / "registry"
    theorem = "Exp020.coefficient_A03_B30_C12"
    control = mode == "control"
    evidence.mkdir()
    project, audit_report = prepare_project(work, mode)
    if mode in GENERATORS:
        generator = GENERATORS[mode]
        claim, registry, theorem = generator.CLAIM, generator.REGISTRY, generator.THEOREM
        (evidence / "source-audit.json").write_text(json.dumps(audit_report, indent=2) + "\n")
        print(json.dumps(audit_report), flush=True)
    shutil.copytree(project, evidence / "project", ignore=shutil.ignore_patterns(".lake"))
    # Exporting Lean's transitive environment requires the standard axiom policy.
    # Check the proof's own dependencies separately, on the exact solution bytes.
    source = (project / "Solution.lean").read_bytes()
    if mode in GENERATORS:
        source += b"\n#print axioms Nat.xor\n"
    if mode == "bilinear":
        for helper in ("Nat.xor_assoc", "Nat.xor_comm", "Nat.xor_self", "Exp020F.scheme",
                       "Exp020F.addLeft", "Exp020F.addRight", "Exp020F.extendPairs"):
            source += f"#print axioms {helper}\n".encode()
    check = subprocess.run(["lean", "--stdin"], cwd=project, timeout=120,
                           input=source + f"\n#print axioms {theorem}\n".encode(),
                           stdout=subprocess.PIPE)
    (evidence / "proof-axioms.txt").write_bytes(check.stdout)
    print(check.stdout.decode(), flush=True)
    check.check_returncode()
    check_dependencies(check.stdout, theorem, mode in GENERATORS)
    if control:
        print("Control compiles with altered term 21 and parity 1", flush=True)

    result = subprocess.run(["axiom-lean-verify", project, "--timeout-seconds", "300"],
                            stdout=subprocess.PIPE, timeout=330)
    report = evidence / "adapter.json"
    report.write_bytes(result.stdout)
    run = json.loads(result.stdout)
    expected = "REJECTED" if control else "ACCEPTED"
    if result.returncode != int(control) or run["status"] != expected:
        raise RuntimeError(f"expected {expected}, got {run}")
    stages = run["comparator_report"]["report"]
    comparison = stages["compare_statements"]["judgement"]
    if comparison != ("failure" if control else "success"):
        raise ValueError(f"unexpected statement comparison: {comparison}")
    print("Statement comparison:", comparison, flush=True)
    if not control:
        kernels = stages["kernel_reports"]
        if kernels.keys() != PARANOID_KERNELS or any(item["judgement"] != "success" for item in kernels.values()):
            raise ValueError("all enabled kernels must accept the proof")
        print("Successful checkers:", sorted(kernels), flush=True)
    raw = subprocess.check_output(["axiom-lean-export", report, project, "--library-claim",
                                   claim, "--source-commit", revision])
    (evidence / "record.json").write_bytes(raw)
    reviewed = json.loads(subprocess.check_output([
        "axiom-lean-recheck", evidence / "record.json", report, project,
        "--bindings", registry / "lean-bindings.json", "--library-claim", claim,
        "--source-commit", revision, "--expect-status", expected,
    ]))
    if (reviewed["consistent"] is not True or reviewed["recorded_status"] != expected
            or reviewed["proofs_executed"] is not False):
        raise ValueError("offline recheck disagrees with execution")
    (evidence / "recheck.json").write_text(json.dumps(reviewed, indent=2) + "\n")
    print("Offline record check:", reviewed["recorded_status"], flush=True)
    record = json.loads(raw)
    candidate = stage(record, result.stdout, project, registry)
    if (candidate["verification_records"] != [record]
            or record["verification"]["status"] != expected
            or record["claim"]["reference"]["value"] != claim):
        raise ValueError("CVR round trip changed the record")
    (evidence / "candidate.json").write_text(json.dumps(candidate, indent=2) + "\n")
    print(expected, record["record_id"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--axiom-commit", required=True)
    parser.add_argument("--packed", action="store_true", help="also check the full packed identity")
    parser.add_argument("--basis", action="store_true", help="compare all 256 basis pairs directly")
    parser.add_argument("--bilinear", action="store_true", help="prove the extension to lists of units")
    args = parser.parse_args()
    args.output.mkdir()
    source = audit()
    print(json.dumps(source), flush=True)
    (args.output / "source-audit.json").write_text(json.dumps(source, indent=2) + "\n")
    modes = ["coefficient", "control"]
    if args.packed:
        modes.append("packed")
    if args.basis:
        modes.append("basis")
    if args.bilinear:
        modes.append("bilinear")
    for mode in modes:
        print("Running", mode, flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            execute(Path(tmp), args.output / mode, args.axiom_commit, mode)


if __name__ == "__main__":
    main()
