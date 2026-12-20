"""Generate phase and inventory figures from tracked project inputs."""
import argparse
import ast
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
STATUS = ROOT / "docs/PROJECT_STATUS.md"
START = "<!-- BEGIN generated project counts -->"
END = "<!-- END generated project counts -->"


def phases(roadmap):
    for section in re.split(r"^## ", roadmap, flags=re.MULTILINE):
        if not section.startswith("Phase "):
            continue
        heading, body = section.split("\n", 1)
        checks = re.findall(r"^- \[([ xX])\] ", body, flags=re.MULTILINE)
        if not checks:
            raise ValueError(f"No checklist in {heading}")
        yield heading.removeprefix("Phase ").replace(" — ", ". ", 1), len(checks) - checks.count(" "), len(checks)


def read(name):
    path = ROOT / "registry" / (name + ".json")
    return json.loads(path.read_text(encoding="utf-8"))[name.replace("-", "_")]


def inventory():
    entities, relations = read("entities"), read("relations")
    touched = {r[key] for r in relations for key in ("subject", "object")}
    repositories = read("repositories")
    discoveries = read("discoveries")
    evidence = [ev for d in discoveries for ev in d["evidence"]]
    targets = sum(d["assessment"]["author_claim"] == "comparison_target" for d in discoveries)
    methods = sum(
        1 for path in (ROOT / "tests").glob("test_*.py")
        for cls in ast.walk(ast.parse(path.read_bytes())) if isinstance(cls, ast.ClassDef)
        for node in cls.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name.startswith("test_")
    )
    return {
        "Repository records": len(repositories),
        "Repositories with no license declaration catalogued": sum(
            r["license"]["status"] == "unknown" for r in repositories),
        "Repository license reviews with a pinned source commit": sum(
            "source_commit" in r["license"] for r in repositories),
        "Typed entities": len(entities),
        "Sourced relationships": len(relations),
        "Entities touching at least one relationship": len(touched),
        "Scientific discovery records": len(discoveries) - targets,
        "Explicit comparison targets": targets,
        "Evidence records": len(evidence),
        "Evidence records with pinpoint locators": sum(bool(ev.get("locator")) for ev in evidence),
        "Canonical verification records": len(read("verification-records")),
        "Python test methods defined in source": methods,
    }


def render():
    lines = [START, "", "## Roadmap progress", "", "| Phase | Completed | Progress |", "|---|---:|---|"]
    for title, completed, total in phases((ROOT / "docs/ROADMAP.md").read_text(encoding="utf-8")):
        filled = round(10 * completed / total)
        bar = "█" * filled + "░" * (10 - filled)
        lines.append(f"| {title} | {completed} / {total} | `{bar}` {completed / total:.0%} |")
    lines += ["", "Each percentage counts checked items within one phase. Scientific quality needs separate review.",
              "", "## Current inventory", "", "| Resource | Count |", "|---|---:|"]
    lines.extend(f"| {key} | {value} |" for key, value in inventory().items())
    lines += ["", "Test counts describe definitions in source. See CI for executed tests and skips. "
              "Experimental verification records are staged separately.", "", END]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    current = STATUS.read_text(encoding="utf-8")
    if current.count(START) != 1 or current.count(END) != 1 or current.index(START) >= current.index(END):
        raise SystemExit("Expected one generated project counts block")
    expected = current.split(START)[0] + render() + current.split(END)[1]
    if args.check and current != expected:
        raise SystemExit("Run python scripts/sync_project_status.py to update the dashboard")
    if not args.check:
        STATUS.write_text(expected, encoding="utf-8")


if __name__ == "__main__":
    main()
