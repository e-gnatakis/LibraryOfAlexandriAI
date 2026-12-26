# Three projects, one local evidence inspection

AXIOM recomputes an exact comparison; the Library links that result to the
recorded scientific evidence; NOEMA carries the resulting counts, report
hashes and limitations in a correlated request and reply. This is a scripted,
deterministic demonstration, not a live interaction between independent agents.

## Run it from locally available repositories

You need Python 3.11+, Git, a current Library checkout containing this example,
and the three historical Git commits listed below. No raw GW150914 strain,
Lean installation, Z3, GPU, paid service or model is required for this preserved-data
demo. The Library's `requirements-ci.txt` installs JSON Schema validation and
its dependencies only; it is sufficient for this demo. Full scientific
reprocessing has additional dependencies and source requirements.

| Role | Repository | Exact commit |
|---|---|---|
| Recreate archived exact-pair CVRs | [AXIOM](https://github.com/e-gnatakis/AXIOM) | `27ed47d1c1fd9e761eb13450ca117a4c4200961d` |
| Recheck using the local method router | AXIOM | `ea9a58cff56d5130671f39d5b104ec7cc1a06cb8` |
| Encode/decode the request and reply | [NOEMA](https://github.com/e-gnatakis/Noema) | `e43e4bfc24946d397eb6ee61a7c9fefec5a2017e` |

The producer and router use different AXIOM revisions. A single full local
AXIOM repository can supply both; there is no need to clone AXIOM twice. A
shallow clone may lack an older commit. Check the Git object exists before
running the commands; if missing, obtain it explicitly from your authorized
repository. No helper automatically fetches or changes your existing branches.
The current Library already contains the pinned archived source data; another
historical Library checkout is unnecessary.

### 1. Prepare detached worktrees and a fresh output directory

From the Library root, in a POSIX shell (Linux/macOS), replace the following
three paths with existing local repository paths. The two AXIOM variables may
point to the same full repository, or separate shallow repositories if that
is how you acquired the exact commits. Stop if any command fails.

```sh
AXIOM_PRODUCER_REPO=/path/to/local/AXIOM
AXIOM_ROUTER_REPO=/path/to/local/AXIOM
NOEMA_REPO=/path/to/local/Noema

# Check that the exact commits are locally available; no network is used.
git -C "$AXIOM_PRODUCER_REPO" cat-file -e '27ed47d1c1fd9e761eb13450ca117a4c4200961d^{commit}'
git -C "$AXIOM_ROUTER_REPO" cat-file -e 'ea9a58cff56d5130671f39d5b104ec7cc1a06cb8^{commit}'
git -C "$NOEMA_REPO" cat-file -e 'e43e4bfc24946d397eb6ee61a7c9fefec5a2017e^{commit}'

WORK=$(mktemp -d)
git -C "$AXIOM_PRODUCER_REPO" worktree add --detach "$WORK/axiom-producer" 27ed47d1c1fd9e761eb13450ca117a4c4200961d
git -C "$AXIOM_ROUTER_REPO" worktree add --detach "$WORK/axiom-router" ea9a58cff56d5130671f39d5b104ec7cc1a06cb8
git -C "$NOEMA_REPO" worktree add --detach "$WORK/noema" e43e4bfc24946d397eb6ee61a7c9fefec5a2017e

python -m venv "$WORK/venv"
source "$WORK/venv/bin/activate"
# Explicit dependency installation; may access the configured package index.
python -m pip install -r requirements-ci.txt
export PYTHONDONTWRITEBYTECODE=1
```

If offline, use an already prepared environment with the pinned dependency or
an authorized local wheelhouse. No code above downloads Git source; acquiring
missing repositories or installing dependencies is a separate explicit setup
step. The detached worktrees keep your existing branches unchanged. The demo
requires clean, exact checkouts, and executes reviewed project source from those
checkouts, not untrusted received messages.

### 2. Recreate the replay and inspect the evidence

```sh
python scripts/replay_exp019_bound_keys.py \
  --axiom-source "$WORK/axiom-producer" --output-dir "$WORK/replay"
python scripts/check_exp019_router.py \
  --axiom-source "$WORK/axiom-router" --replay-dir "$WORK/replay" \
  > "$WORK/inspection.json"

# Review the two local CVRs and the independently bound comparison report.
python -m json.tool "$WORK/replay/qmaps/replay/record.json"
python -m json.tool "$WORK/replay/correlations/replay/record.json"
python -m json.tool "$WORK/inspection.json"
```

The wrapper writes a new replay directory outside all repositories, reuses
pinned preserved JSON and expected-key design, and checks the historical report
digests. Fresh CVR timestamp/ID bytes differ. In the inspection, verify both
claims and comparison outcomes, the source/report pins, and canonical count 0.
Do not treat a received, self-consistent envelope as independent evidence.

### 3. Explicitly pin the two locally inspected regenerated records and run NOEMA

Only after reviewing the locally produced records and inspection report above,
compute their byte digests independently of the router output and pass both
pins to the integrated example:

```sh
qmap_pin=$(python -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$WORK/replay/qmaps/replay/record.json")
correlation_pin=$(python -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$WORK/replay/correlations/replay/record.json")

python examples/integrated_demo/demo.py \
  --axiom-source "$WORK/axiom-router" --noema-source "$WORK/noema" \
  --replay-dir "$WORK/replay" \
  --qmap-record-pin "$qmap_pin" --correlation-record-pin "$correlation_pin"
```

This completes a deterministic local replay/evidence linkage and exact NOEMA
wire roundtrip. Add `--json` for machine-readable evidence, decoded messages,
complete cold wire in UTF-8 hex, hash and exact warm/cold byte lengths (LF
separators, no terminal LF). Keep `$WORK/inspection.json` and the replay if you
want to inspect their provenance later. When you no longer need the detached
worktrees, remove them explicitly with `git worktree remove` in the corresponding
source repository; the guide does not automatically delete files or outputs.

### Alternative: already have the original historical replay directory?

Use the same pinned router/NOEMA worktrees and skip Step 2. The integrated
example defaults to the historical CVR digests independently pinned in the
[handoff](../../experiments/exp019-replay/bound-key-handoff.json):

```sh
python examples/integrated_demo/demo.py \
  --axiom-source "$WORK/axiom-router" --noema-source "$WORK/noema" \
  --replay-dir /path/to/original-historical-replay
```

The [acceptance test](test_demo.py) exercises exact repeatability and tamper
rejection for those original historical CVRs. It does not accept a regenerated
CVR as the original; use the explicit pins in Step 3 for regenerated records.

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

## Pinned registry metadata handoff (16a06c3 snapshot)

A separate small example exercises the pinned saved-envelope method,
without depending on historical EXP-019 CVRs. It uses public Library metadata
at `16a06c384ba00ed540a53e887404e52b17d42f11`, preserved byte-for-byte in [frozen-registry](frozen-registry/). Later changes to the live registry do not silently rebaseline this historical result. The independent discovery ID
list defines the expected keys and value `1`; the typed claim entities define
actual counts of matching `discovery_id` links. Unknown or non-claim references
fail closed. This is a **metadata consistency check, not a scientific claim**.

Use the Library CI dependencies, a clean AXIOM checkout at
`e7c28670a71136b3a86d9448c7e7154790060cda` and clean NOEMA checkout at
`5396667dfac21fa31629523bf61d1c6bb1dee374`. As above, prepare exact detached
worktrees explicitly from local repositories; no executable fetches remote code.
Choose a fresh output directory outside every checkout:

```sh
python examples/integrated_demo/registry_metadata.py \
  --axiom-source /path/to/clean/AXIOM-e7c2867 \
  --noema-source /path/to/clean/NOEMA-5396667 \
  --output-dir /path/to/new/metadata-handoff
```

The independently derived projection and expected report digest precede AXIOM's
execution. The example runs AXIOM, pins the newly emitted local CVR bytes, saves
its router envelope and rechecks it via the actual saved-envelope method using
all six independent/local raw artifact pins. The scoped Library attribution
(`library-attribution.json`) validates portability but explicitly denies
canonical admission. Current NOEMA 0.3 encodes and decodes the correlated reply
with exact report/envelope hashes and limits. Observed result: **7/7 exact
metadata links, 0 mismatches, ACCEPTED comparison and CONSISTENT replay**;
canonical verification count remains 0. Newly emitted CVR/envelope/wire
hashes vary with timestamps; no proof, truth or producer authentication is
claimed. Output is local only, not a scientific review or network call.

Run the actual negative and tamper acceptance tests with the same checkouts:

```sh
python examples/integrated_demo/test_registry_metadata.py \
  --axiom-source /path/to/clean/AXIOM-e7c2867 \
  --noema-source /path/to/clean/NOEMA-5396667
```

The test uses temporary outputs, changes a saved-envelope verdict to ensure
independent replay rejects the tampering, and removes one synthetic metadata
link while preserving the original independent seven-key design (6/7 match,
1 mismatch, REJECTED). Original public registry files are never altered.
