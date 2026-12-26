# Discover submitted candidates locally

The scientific graph and current claim API are intentionally unchanged. This separate, read-only view finds three previously archived candidate submissions, including a proposed study that has not been calculated yet. It is an artifact-integrity view, **not scientific review**.

From a trusted checkout, install the existing project requirements, then run:

```sh
python -B scripts/candidate_overlay.py
python -B scripts/candidate_overlay.py --query 'missing provenance declaration'
python -B scripts/candidate_overlay.py --id codata2022-proton-electron-ratio-rounding-consistency
python -B scripts/candidate_overlay.py --query 'https://www.nist.gov/open/license' --json
```

The first command lists all three records for comparison without a common score or inferred relationship. A case-insensitive literal query matches only explicit submitted IDs, titles, claims, scopes, provenance, source IDs/URLs/locators/support/declared license/terms/digest, and open-obligation text. Matched field paths are returned in sorted order. Candidate ID selection is exact. Unknown IDs and invalid queries fail with exit 2, while a valid literal query with no matches succeeds with an empty list. No source URL is fetched.

| Candidate | Intake calculation | Archived synthetic example disposition | Open obligations |
|---|---|---|---:|
| CODATA 2022 rounded mass-ratio consistency | NOT_PERFORMED (generic intake); separate exact rounding report has OVERLAP / synthetic DISJOINT control | None | 5 |
| NOAA equal-weight monthly means | SCOPED_ARITHMETIC_MATCH: 53.87775 ppm, distinct from annual data's 53.878 ppm | READY_FOR_INDEPENDENT_REVIEW | 4 |
| Palmer Penguins flipper-length proposal | NOT_PERFORMED; no result asserted | DEFERRED | 9 |

**All three are UNREVIEWED.** The two example dispositions are synthetic declarations from the local review-history demonstration, not actual reviewer actions. Every obligation remains open. The CODATA report recomputes three pinned normalized numeric rows using exact rational rounding arithmetic. Its original raw source table is not bundled or checked by the overlay; [the source recheck workflow](../codata-metrology/README.md) is separate. Stated measurement uncertainty is not propagated, and overlap is not a new measurement or scientific verification. NOAA arithmetic is over published monthly aggregates, not raw measurements. Palmer's source provenance and license declaration remain missing in this proposal. Its separate existing body-mass evidence is not transferred to the flipper-length claim.

For automation, `--json` emits deterministic UTF-8 `LIBRARY-CANDIDATE-DISCOVERY/0.1` with sorted rows and matched paths, exact pinned queue/report paths and digests, the complete intake row, the synthetic disposition where applicable, and a separate typed CODATA result. An all-record export from this snapshot has SHA-256 `976441c72adb517b15aef3af177bcff6a44dadc9f81ac9f844f162437f7fb314`.

Integrity checks use nine exact fixed artifact pins from #76/#77/#82, reconstruct both queues, validate all three submissions jointly for unique IDs and claims, reconstruct history, and independently recompute the bounded CODATA arithmetic from retained facts. Source trust and legal rights remain unresolved. The command performs no arbitrary queue import, remote access, write, scientific admission, graph inference, external review, or canonical promotion. Any new archived submission requires an explicit reviewed overlay profile change; existing registry/API/packet snapshots and safe Explorer assets are untouched. This is a local CLI/JSON interface, not a browser or hosted service.

The independent [preimplementation expectations](frozen-expectations.json) and actual regression tests exercise known query matches, exact statuses, CLI parity, missing artifacts and altered archives with updated digest declarations. To repeat:

```sh
python -B -m unittest discover -s tests -p test_candidate_overlay.py -v
```
