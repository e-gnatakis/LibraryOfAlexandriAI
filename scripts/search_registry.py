#!/usr/bin/env python3
"""Search the version-controlled Library registries using only Python stdlib."""
import argparse
from collections import defaultdict, deque
import json
import sys
from pathlib import Path

DEFAULT_REGISTRY = Path(__file__).resolve().parents[1] / 'registry'

def load_registries(registry_dir=DEFAULT_REGISTRY):
    names = ('repositories', 'entities', 'relations', 'discoveries')
    return {name: json.loads((Path(registry_dir) / f'{name}.json').read_text(encoding='utf-8'))[name]
            for name in names}

def searchable_text(value, prefix=''):
    parts = []
    if isinstance(value, dict):
        for key, child in value.items():
            parts.extend(searchable_text(child, f'{prefix}.{key}' if prefix else key))
    elif isinstance(value, list):
        for child in value:
            parts.extend(searchable_text(child, prefix))
    elif value is not None:
        parts.append((prefix, str(value)))
    return parts

def build_records(registries):
    records = []
    for item in registries['repositories']:
        records.append({'record_type': 'repository', 'id': item['id'], 'title': item['title'], 'record': item})
    for item in registries['entities']:
        records.append({'record_type': item.get('type', 'entity'), 'id': item['id'], 'title': item['title'], 'record': item})
    for item in registries['discoveries']:
        records.append({'record_type': 'discovery', 'id': item['id'], 'title': item['title'], 'record': item})
    return records

def score_record(record, query):
    q = query.casefold().strip()
    fields = searchable_text(record['record'])
    matches = [key for key, value in fields if q in value.casefold()]
    if not matches:
        return 0, []
    rid = record['id'].casefold()
    title = record['title'].casefold()
    canonical = str(record['record'].get('canonical_url', '')).casefold()
    if q == rid or q == canonical:
        score = 100
    elif q == title:
        score = 90
    elif q in title:
        score = 70
    elif q in rid or q in canonical:
        score = 60
    else:
        score = 20
    return score, sorted(set(matches))

def search_records(registries, query, record_type=None, limit=20):
    results = []
    for record in build_records(registries):
        if record_type and record['record_type'] != record_type:
            continue
        score, matched_fields = score_record(record, query)
        if score:
            results.append({**record, 'score': score, 'matched_fields': matched_fields})
    results.sort(key=lambda item: (-item['score'], item['title'].casefold(), item['id']))
    return results[:limit]

def find_record(registries, record_id):
    for record in build_records(registries):
        if record['id'] == record_id:
            return record
    return None

def related_records(registries, entity_id):
    entities = {item['id']: item for item in registries['entities']}
    if entity_id not in entities:
        repo = next((r for r in registries['repositories'] if r['id'] == entity_id), None)
        for node in entities.values():
            if ((node['type'] == 'claim' and node.get('discovery_id') == entity_id)
                    or (repo and node['type'] == 'repository'
                        and node.get('canonical_url') == repo['canonical_url'])):
                entity_id = node['id']
                break
    relations = []
    for relation in registries['relations']:
        if entity_id not in (relation['subject'], relation['object']):
            continue
        subject = entities.get(relation['subject'], {'id': relation['subject']})
        obj = entities.get(relation['object'], {'id': relation['object']})
        relations.append({'relation': relation, 'subject': subject, 'object': obj})
    return relations

def review_impact(registries, entity_id):
    """Shortest recorded dependency trail to each claim that may need review."""
    entities = {e["id"]: e for e in registries["entities"]}
    if entity_id not in entities:
        aliases = {e["discovery_id"]: e["id"] for e in entities.values() if e.get("discovery_id")}
        if entity_id not in aliases:
            raise ValueError(f"Unknown entity or discovery: {entity_id}")
        entity_id = aliases[entity_id]
    reverse = defaultdict(list)
    for edge in registries["relations"]:
        if edge["predicate"] == "depends_on":
            reverse[edge["object"]].append(edge)
    queue = deque([(entity_id, [])])
    seen = {entity_id}
    output = []
    while queue:
        node, path = queue.popleft()
        for edge in sorted(reverse[node], key=lambda r: r["id"]):
            claim = edge["subject"]
            if claim in seen:
                continue
            seen.add(claim)
            trail = [*path, edge]
            queue.append((claim, trail))
            output.append({"claim": claim, "action": "reassess", "trail": trail})
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description='Search the Library of AlexandriAI local JSON registries.')
    parser.add_argument('query', nargs='?', help='Text, stable ID, DOI/arXiv identifier, or URL to search for.')
    parser.add_argument('--type', dest='record_type', help='Filter by record type (repository, paper, claim, artifact, dataset, review, discovery, etc.).')
    parser.add_argument('--limit', type=int, default=20, help='Maximum results to return (default: 20).')
    parser.add_argument('--json', action='store_true', help='Emit machine-readable JSON.')
    parser.add_argument('--impact', metavar='ID', help='Follow recorded dependencies backwards to claims needing review.')
    parser.add_argument('--related', metavar='RECORD_ID', help='Show sourced relations touching a discovery, repository or entity ID.')
    parser.add_argument('--show', metavar='RECORD_ID', help='Display the complete record, including evidence and limitations.')
    parser.add_argument('--registry-dir', type=Path, default=DEFAULT_REGISTRY, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.limit < 1:
        parser.error('--limit must be at least 1')
    try:
        registries = load_registries(args.registry_dir)
        if args.impact:
            output = review_impact(registries, args.impact)
        elif args.show:
            output = find_record(registries, args.show)
        elif args.related:
            output = related_records(registries, args.related)
        else:
            if not args.query:
                parser.error('provide a search query or --related RECORD_ID')
            output = search_records(registries, args.query, args.record_type, args.limit)
        if args.json:
            print(json.dumps(output, indent=2, ensure_ascii=False))
        elif args.impact:
            if not output:
                print("No registered dependents.")
            for item in output:
                print("Reassess", item["claim"])
                for edge in item["trail"]:
                    print(" ", edge["subject"], "depends on", edge["object"], *edge["source_urls"])
        elif args.show:
            if output is None:
                print(f'No record found with ID {args.show}.')
            else:
                print(json.dumps(output['record'], indent=2, ensure_ascii=False))
        elif args.related:
            if not output:
                print(f'No registered relations for {args.related}.')
            for item in output:
                rel = item['relation']
                print(f"{item['subject'].get('title', rel['subject'])} --{rel['predicate']}--> {item['object'].get('title', rel['object'])}")
                print(f"  Basis: {rel['basis']} | Sources: {', '.join(rel['source_urls'])}")
        else:
            if not output:
                print('No matching records.')
            for item in output:
                print(f"[{item['record_type']}] {item['title']} ({item['id']})")
                print(f"  Match score: {item['score']} | Fields: {', '.join(item['matched_fields'])}")
                url = item['record'].get('canonical_url')
                if url:
                    print(f'  {url}')
    except (OSError, KeyError, TypeError, ValueError) as exc:
        print(f'Registry search failed: {exc}', file=sys.stderr)
        return 1
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
