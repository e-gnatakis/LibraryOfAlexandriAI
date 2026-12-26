# Discover your own local candidate queue

The fixed [candidate browser archive](../candidate-overlay/README.md) contains only three historical submissions. This separate CLI accepts a caller-selected local directory, candidate original JSON files, and an independently retained exact queue digest from the existing [candidate intake](../candidate-intake/README.md) workflow. It supports the existing local review-history lifecycle as well. Unlike the public example, it does not add your private materials to the repository or browser.

For example, after preparing `candidate.json` in an owner-controlled directory, submit it to a new child directory outside the trusted repository checkout:

```sh
python -B scripts/candidate_intake.py submit /your/local/candidates/candidate.json \
  --output-dir /your/local/candidates/queue
```

Retain the `queue_sha256` printed by intake separately. To inspect your own queue, from the trusted checkout:

```sh
python -B scripts/owner_candidate_discovery.py \
  --root /your/local/candidates \
  --candidate candidate.json --queue queue/queue.json \
  --queue-sha256 YOUR_RETAINED_QUEUE_SHA256
```

Repeat `--candidate` in the exact original order for a multi-candidate queue. After appending decisions using [candidate review](../candidate-review/README.md), pass `--declaration declaration1.json --declaration declaration2.json` in original history order, `--history history2/history.json`, and `--history-sha256 YOUR_RETAINED_HISTORY_SHA256`. Original declarations and both independently retained pins are essential; the CLI reconstructs them rather than trusting summary decisions.

Add `--query 'missing provenance declaration'` to find explicit matching field paths in supplied claim, source and obligation text. Use `--id EXACT_CANDIDATE_ID` for exact selection or `--json` for deterministic machine-readable `LIBRARY-OWNER-CANDIDATE-DISCOVERY/0.1`. Valid unmatched literal queries return zero records; unknown IDs, invalid inputs or missing digest/history components fail with exit 2 and no candidate output. Generic submissions remain `UNREVIEWED` / `NOT_PERFORMED`; any supported fixed NOAA arithmetic stays narrowly scoped. Synthetic and unauthenticated local declarations are clearly distinct, every review obligation remains open, and no scientific review or actual legal clearance is established. This interface cannot attach arbitrary research reports.

Only caller-selected relative `.json` file names are read under the chosen directory (at most eight safe path components; no absolute input names, path traversal, symlinks, URLs, or duplicate artifact names). Bounds: 20 original candidates, 40 original declarations, 64 KiB each, 2 MiB queue and 4 MiB history subject to the inherited local reader cap. JSON nesting is bounded at 64 levels before recursive decoding/validation; malformed deeply nested input and invalid command arguments produce redacted exit-2 diagnostics. The command performs no remote retrieval, execution of submitted content, writes, graph mutation, canonical admission or automatic obligation closure. It uses exact existing registry snapshot validation; old queues from incompatible registries may fail closed. File names/paths are not included in the output or validation diagnostics. **Submitted record content itself is intentionally visible** in the local output, so do not share exports containing private submitted material unless appropriate. Reviewer declarations are not authenticated, and local digests prove byte integrity against a caller's retained pins, not author/source identity or scientific correctness.

The [prefrozen test targets](frozen-expectations.json) describe a clearly illustrative bill-depth proposal, not a result or real human decision. The end-to-end test creates a temporary local submission with the actual intake CLI, then creates a synthetic changes-requested example and appends an unauthenticated local-declaration fixture using actual review commands, retaining all nine obligations and no asserted numerical result. It checks query output, exact old public archive bytes, tampered repinned histories/queues, global ID collisions and rejected paths/controls.

```sh
python -B -m unittest discover -s tests -p test_owner_candidate_discovery.py -v
```
