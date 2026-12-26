#!/usr/bin/env python3
"""Read caller-owned candidate submissions with exact queue/history pins; never import them."""
import argparse
from pathlib import Path, PurePosixPath
import re
import sys
from inspect_evidence import read_local, read_json, require
import candidate_intake as intake
import candidate_review as review
from candidate_overlay import search_fields


MAX_JSON_DEPTH = 64


def bound_json_depth(raw):
    """Linear lexical nesting check before invoking recursive JSON/schema parsers."""
    depth = 0
    quoted = escaped = False
    for byte in raw:
        if quoted:
            if escaped:
                escaped = False
            elif byte == 92:  # backslash
                escaped = True
            elif byte == 34:  # quote
                quoted = False
        elif byte == 34:
            quoted = True
        elif byte in (91, 123):  # [ {
            depth += 1
            require(depth <= MAX_JSON_DEPTH, "local JSON nesting exceeds bound")
        elif byte in (93, 125):  # ] }
            depth -= 1
            require(depth >= 0, "invalid JSON nesting")
    require(depth == 0 and not quoted, "invalid JSON structure")


def local(root, name, limit):
    require(isinstance(name, str) and 1 <= len(name) <= 256, "invalid local artifact name")
    part = PurePosixPath(name)
    require(len(part.parts) <= 8 and name == '/'.join(part.parts) and not part.is_absolute()
            and all(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', p) for p in part.parts)
            and part.suffix == '.json', "invalid local artifact name")
    raw = read_local(root, name)
    require(len(raw) <= limit, "local artifact exceeds size bound")
    bound_json_depth(raw)
    return raw


def reconstruct(root, candidates, queue_name, queue_pin, declarations=(), history_name=None, history_pin=None):
    require(1 <= len(candidates) <= 20, "one to twenty candidate originals required")
    require(review.is_sha(queue_pin), "invalid queue pin")
    require((history_name is None) == (history_pin is None), "history and digest required together")
    require((history_name is None) == (not declarations), "history needs all original declarations")
    require(len(declarations) <= 40, "too many review declarations")
    require(history_pin is None or review.is_sha(history_pin), "invalid history pin")
    names = [*candidates, queue_name, *declarations] + ([history_name] if history_name else [])
    require(len(names) == len(set(names)), "duplicate artifact name")
    # The caller selects the root; no paths contained in the JSON are followed.
    root = Path(root)
    require(root.is_dir() and not root.is_symlink(), "invalid caller root")
    originals = [local(root, name, 65536) for name in candidates]
    queue_raw = local(root, queue_name, 2 * 1024 * 1024)
    expected = intake.queue(originals)
    require(intake.digest(queue_raw) == queue_pin and intake.encode(expected) == queue_raw, "queue reconstruction differs")
    decisions = {}
    if history_name is not None:
        decls = [local(root, name, 65536) for name in declarations]
        history_raw = local(root, history_name, 4 * 1024 * 1024)
        reconstructed = review.history(originals, queue_raw, queue_pin, decls)
        require(intake.digest(history_raw) == history_pin and intake.encode(reconstructed) == history_raw, "history reconstruction differs")
        for d in reconstructed['decisions']:
            decisions.setdefault(d['declaration']['candidate_id'], []).append(d)
    rows = []
    for r in expected['rows']:
        cid = r['candidate']['id']
        rows.append({**r, 'history': decisions.get(cid, []), 'matched_fields': []})
    return {'format': 'LIBRARY-OWNER-CANDIDATE-DISCOVERY/0.1', 'queue_sha256': queue_pin, 'history_sha256': history_pin,
            'registry_source_sha256': expected['registry_source_sha256'], 'artifact_integrity_checked': True,
            'source_authenticated': False, 'scientific_review_performed': False, 'reviewer_authenticated': False,
            'canonical_promotion_authorized': False, 'registry_mutated': False, 'graph_relations_inferred': False,
            'network_used': False, 'rows': sorted(rows, key=lambda r: r['candidate']['id'])}


def query(doc, candidate_id=None, literal=None):
    require(candidate_id is None or literal is None, "choose candidate ID or literal query")
    for value in (candidate_id, literal):
        if value is not None:
            require(isinstance(value, str) and 1 <= len(value) <= 256 and bool(value.strip()), "invalid query length")
            intake.safe_text(value)
    rows = doc['rows']
    if candidate_id is not None:
        require(candidate_id in {r['candidate']['id'] for r in rows}, "unknown candidate ID")
        rows = [r for r in rows if r['candidate']['id'] == candidate_id]
    matched = []
    for row in rows:
        paths = sorted(k for k, v in search_fields(row).items() if literal is not None and literal.casefold() in v.casefold())
        if literal is None or paths:
            matched.append({**row, 'matched_fields': paths})
    return {**doc, 'query': {'candidate_id': candidate_id, 'literal': literal}, 'rows': matched}


def render(doc):
    lines = ['Caller-owned local candidate discovery — UNREVIEWED, no canonical admission',
             f"Queue SHA-256: {doc['queue_sha256']}", f"History SHA-256: {doc['history_sha256'] or 'not supplied'}",
             f"Matches: {len(doc['rows'])}", 'Archive integrity checked; identities, sources and scientific truth not authenticated.']
    for r in doc['rows']:
        c = r['candidate']
        lines += ['', f"Candidate ID: {c['id']}", f"Submitted title: {c['title']}", f"Submitted claim: {c['claim']}",
                  f"Scope: {c['scope']}", f"Declared provenance: {c['provenance'] or 'not supplied'}", f"Review status: {r['review_status']}",
                  f"Intake calculation: {r['calculation']['state']}"]
        if 'actual_difference_ppm' in r['calculation']:
            lines.append(f"Scoped NOAA monthly calculation: {r['calculation']['actual_difference_ppm']} ppm (annual: {r['calculation']['existing_annual_difference_ppm']} ppm)")
        for e in c['evidence']:
            lines += [f"Evidence ID: {e['id']}", f"  Source URL: {e['url']}", f"  Supports: {e['supports']}",
                      f"  Locator: {e['locator'] or 'not supplied'}", f"  Artifact SHA-256: {e['artifact_sha256'] or 'not supplied'}",
                      f"  Source-declared license: {e['license_declared'] or 'not supplied'} (not independently verified)", f"  Declared terms URL: {e['license_source_url'] or 'not supplied'}"]
        for d in r['history']:
            decl = d['declaration']
            label = 'Synthetic test declaration, not actual scientific review' if decl['declaration_kind'] == 'synthetic_test' else 'Unauthenticated local declaration, not scientific review'
            lines += [f"{label}: {decl['disposition']}", f"  Declared reviewer: {decl['reviewer_declared']}", f"  Declared reason: {decl['reason']}", f"  Decision SHA-256: {d['decision_sha256']}"]
        if not r['history']:
            lines.append('Review declaration: not supplied')
        lines += [f'OPEN obligation: {x}' for x in r['obligations']]
        lines += [f'Limitation: {x}' for x in c['limitations']]
        if r['matched_fields']:
            lines.append('Matched fields: ' + ', '.join(r['matched_fields']))
    return '\n'.join(lines) + '\n'


class RedactedParser(argparse.ArgumentParser):
    def error(self, message):
        # argparse normally echoes unknown argument values and malformed paths.
        self.exit(2, 'Owner candidate discovery unavailable: invalid command arguments. Use --help.\n')


def main():
    parser = RedactedParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True, help='Caller-selected local input directory')
    parser.add_argument('--candidate', action='append', required=True, help='Relative candidate original JSON; repeat in original queue order')
    parser.add_argument('--queue', required=True, help='Relative queue JSON')
    parser.add_argument('--queue-sha256', required=True)
    parser.add_argument('--declaration', action='append', default=[], help='Relative original declaration JSON; repeat in original history order')
    parser.add_argument('--history', help='Relative history JSON')
    parser.add_argument('--history-sha256')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--id')
    group.add_argument('--query')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    try:
        d = reconstruct(args.root, args.candidate, args.queue, args.queue_sha256, args.declaration, args.history, args.history_sha256)
        doc = query(d, args.id, args.query)
        if args.json:
            sys.stdout.buffer.write(intake.encode(doc))
        else:
            print(render(doc), end='')
    except (ValueError, KeyError, TypeError, OSError, RecursionError):
        # Never echo caller-local paths or malformed untrusted payloads in diagnostics.
        parser.exit(2, 'Owner candidate discovery unavailable: invalid local inputs, pins, scope or query.\n')
    except Exception as exc:
        from jsonschema.exceptions import ValidationError
        if isinstance(exc, ValidationError):
            parser.exit(2, 'Owner candidate discovery unavailable: invalid candidate schema.\n')
        raise


if __name__ == '__main__':
    main()
