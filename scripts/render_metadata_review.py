#!/usr/bin/env python3
"""Render read-only metadata suggestions as a human-reviewable Markdown report."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path


def display(value):
    if value is None:
        return "—"
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True)
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_report(report):
    suggestions = report.get("suggestions") or []
    errors = report.get("errors") or []
    by_entity = defaultdict(list)
    for item in suggestions:
        by_entity[item.get("entity_id", "unknown")].append(item)

    lines = [
        "# Metadata enrichment review",
        "",
        f"- Profile: `{report.get('profile', 'unknown')}`",
        f"- Generated: {report.get('generated_at', 'unknown')}",
        f"- Canonical registry modified: **{str(report.get('canonical_registry_modified', 'unknown')).lower()}**",
        "- Decision rule: suggestions are candidates only; no field is approved by this report.",
        "",
    ]

    if not by_entity:
        lines.extend(["No metadata suggestions were returned.", ""])

    for entity_id in sorted(by_entity):
        records = by_entity[entity_id]
        lines.extend([f"## {entity_id}", ""])
        identifiers = sorted({
            f"{item.get('source')}: {item.get('doi') or item.get('arxiv_id') or 'identifier unavailable'}"
            for item in records
        })
        lines.extend([f"- {value}" for value in identifiers])
        lines.append("")

        field_rows = []
        values_by_field = defaultdict(set)
        for item in records:
            for field, change in (item.get("suggested_fields") or {}).items():
                candidate = change.get("suggested")
                values_by_field[field].add(json.dumps(candidate, ensure_ascii=False, sort_keys=True))
                field_rows.append((field, item.get("source", "unknown"), change.get("current"), candidate))

        if not field_rows:
            lines.extend(["No field differences detected by the current comparison rules.", ""])
        else:
            lines.extend([
                "| Field | Source | Current value | Suggested value | Review signal |",
                "|---|---|---|---|---|",
            ])
            for field, source, current, candidate in sorted(field_rows, key=lambda row: (row[0], row[1])):
                conflict = len(values_by_field[field]) > 1
                signal = "**SOURCE DISAGREEMENT**" if conflict else "Candidate"
                lines.append(
                    f"| {display(field)} | {display(source)} | {display(current)} | {display(candidate)} | {signal} |"
                )
            lines.append("")

        digests = sorted({item.get("response_sha256") for item in records if item.get("response_sha256")})
        if digests:
            lines.extend(["Response digests:", *[f"- `{digest}`" for digest in digests], ""])

    if errors:
        lines.extend(["## Retrieval errors", ""])
        lines.extend(["| Entity | Source | Identifier | Error |", "|---|---|---|---|"])
        for error in errors:
            lines.append(
                "| "
                + " | ".join(display(error.get(key)) for key in ("entity_id", "source", "doi") )
                + f" | {display(error.get('error'))} |"
            )
        lines.append("")

    lines.extend([
        "## Review safeguards",
        "",
        "- Do not copy suggestions into canonical registries without checking the source record.",
        "- A source disagreement is a review flag, not an automatic choice of winner.",
        "- Metadata agreement does not validate the scientific claims in a paper.",
        "- Preserve the raw JSON report alongside this rendered view for provenance.",
        "",
    ])
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON output from scripts/enrich_metadata.py")
    parser.add_argument("--output", type=Path, help="Write Markdown to this path; default stdout.")
    args = parser.parse_args(argv)
    try:
        report = json.loads(args.input.read_text(encoding="utf-8"))
        rendered = render_report(report)
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            print(rendered, end="")
        return 0
    except (OSError, json.JSONDecodeError, TypeError) as exc:
        parser.exit(2, f"Metadata review rendering failed: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
