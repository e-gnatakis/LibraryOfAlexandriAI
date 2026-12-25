# Three projects, one local evidence inspection

AXIOM recomputes an exact comparison; the Library links that result to the
recorded scientific evidence; NOEMA carries the resulting counts, report
hashes and limitations in a correlated request and reply. This is a scripted,
deterministic demonstration, not a live interaction between independent agents.

## Run it

Use the Library CI Python dependencies and Git. Prepare clean local checkouts
of AXIOM at `ea9a58cff56d5130671f39d5b104ec7cc1a06cb8` (the revision
already required by the Library's router adapter) and NOEMA at
`e43e4bfc24946d397eb6ee61a7c9fefec5a2017e`. The latter codec is pinned by
SHA-256 as well as commit/tree. The program itself neither clones nor contacts
a remote system.

Provide the historical replay directory, if available, or regenerate the
bound-key replay using the earlier AXIOM producer and documented
[EXP-019 procedure](../../experiments/exp019-replay/README.md). Historical
CVRs have independently pinned hashes in the [handoff](../../experiments/exp019-replay/bound-key-handoff.json).
Fresh wrapper output has different CVR timestamp/ID bytes; pin both regenerated
records separately after local inspection (not by trusting a received envelope).

```sh
python examples/integrated_demo/demo.py \
  --axiom-source /path/to/AXIOM-ea9a58c \
  --noema-source /path/to/NOEMA-e43e4bf \
  --replay-dir /path/to/historical-replay
```

For regenerated replay add both `--qmap-record-pin SHA256` and
`--correlation-record-pin SHA256`, using the corresponding
`qmaps/replay/record.json` and `correlations/replay/record.json` digests.
The other projected artifact and report pins remain the original independently
reviewed handoff values. Add `--json` for machine-readable output, including
the verified evidence, decoded messages, complete cold wire in UTF-8 hex,
hash, and exact warm/cold byte lengths (LF separators, no terminal LF).
The human output includes the actual wire frames and comparison results.

## Observed local result

| Comparison | Exact matches | Different | Recorded status |
|---|---:|---:|---|
| Preserved Q-map digest strings | 18,400 / 18,400 | 0 | ACCEPTED |
| Preserved binary64 correlation values | 2,710 / 27,600 | 24,890 | REJECTED |

Both replays are consistent. The NOEMA 0.3 request/reply normalized roundtrip
and byte re-encoding are exact: 1,190 warm bytes, 1,243 cold bytes, SHA-256
`b68d85280cfba8d40cc37dddbae3a74538bebcb1f6bc8050de4ab9c00feb1cdb`.
These are complete wire bytes, not model token or semantic fidelity metrics.
Codec distribution is excluded. No underlying Q-map arrays or raw strain
were retained. No cause of the numerical discrepancies or scientific truth
is established; canonical registry remains empty. No authority or
authentication is conferred by the NOEMA message.

The example trusts controlled local checkouts and independently reviewed
artifacts; it is not an untrusted-code or concurrent-filesystem sandbox.
The fixed NOEMA source is loaded from its verified bytes rather than a
local cached bytecode file; received messages are inert.
