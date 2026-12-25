# EXP-020 origin correspondence review — 2026-12-25

## Checked historical source artifacts

During this review, the GitHub Actions artifact API and the original workflow
job logs were independently retrieved for each of the three archived runs.
The API reported the original artifact ID, corresponding Library commit, and
SHA-256 digest shown below. The successful job logs reported the same uploaded
ZIP digests, and the original ZIPs were downloaded and locally byte-hashed.

| CI run and job | Artifact ID | Library source commit | ZIP SHA-256 |
| --- | ---: | --- | --- |
| [50598855042, job 156128979498](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50598855042/job/156128979498) | 17354494261 | `0fa0021b66748a01ba1ccc6907b9cc31fdd845e1` | `288a89bf24a6be19025dfb5a8e2f994c8cc0c70573a751a2dee668272f86e880` |
| [50606046735, job 156151476618](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50606046735/job/156151476618) | 17357912049 | `33ccc3fe3cb262cd699cdfd5493cedfc7639fda0` | `6988e71aa725d6b5d04b17aa1b958cf1755427eb168554b1da9f1aa86080f8c0` |
| [50685170744, job 156399490783](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50685170744/job/156399490783) | 17390275870 | `4f8f56127916c3059dab718fd740966b71a6e047` | `7612e3ed7ab45df3343ba1548be782dd9124340f2894e47759dfb2770c1f4305` |

All three byte hashes matched the pinned archive manifests, **3/3**.
The original ZIPs contained 34, 49 and 61 files respectively. All 144 ZIP
entries passed the CRC check, and **39/39 selected preserved archive members**
(13 per run) matched the corresponding original ZIP member SHA-256. The
additional contents of the original ZIPs were not adjudicated or incorporated
into the Library's candidate docket.

The job logs also contain the following five preserved CVR identities with
their respective recorded comparator judgments, including the negative control:

| CVR report digest (suffix of `cvr:lean:` ID) | Historical run | Recorded status |
| --- | ---: | --- |
| `3cc057898bbfba8d32a3f35e2a5c4b9dc51f3a656763474bcd074d07ee231b55` | 50598855042 | ACCEPTED |
| `4d8f4dfca1064f901608dec9a12456cb7b985afd3b13f5b368d625a7fc8e212c` | 50598855042 | REJECTED (negative control) |
| `9e0398098aedd523ae38084ca0dd3bca04962f66e0a499d3d23d353d8d0c5e5f` | 50598855042 | ACCEPTED |
| `61e43607457cd2eaca9d0620fa1b74db747b0837b006e94dc2dbb4c3b5ce380a` | 50606046735 | ACCEPTED |
| `17d7e4690eae5238d82486e80ba8f3d9f3511d1c19d09b4f42c26a7567be0b83` | 50685170744 | ACCEPTED |

These observations corroborate the archived provenance with the platform's
historical artifacts and logs. They do not authenticate a human reviewer,
prove an independent scientific interpretation, or constitute a signature
of the producer. No Lean kernel was executed in this review.

## Reproducible preflight and current blockers

While the original workflow artifacts remain accessible, download the above
artifact IDs into a new local directory, naming them by workflow run ID
(`50598855042.zip`, `50606046735.zip`, `50685170744.zip`). Run:

```sh
python scripts/audit_exp020_archive.py --review-preflight --origin-zip-dir /path/to/original-zips
```

Without the optional directory the preflight still reports canonical intake
obligations, but original ZIPs are explicitly unchecked. Artifacts may expire;
this review does not promise their future availability.

Current canonical inventory: zero verification records. The four exact CVR
statement IDs are present in the **experiment-local** reviewed binding
registries, but not in the canonical claim catalogue or canonical
`lean-bindings.json`. Existing broader AlphaTensor rank-47 evidence links do
not substitute for the narrower C/D/E/F statement bindings. This difference
must be resolved explicitly through a scientific-scope and canonical-identity
review; it is not appropriate to register narrower statements under the
broader claim identifier simply to satisfy ingestion.

The preflight therefore reports all four positive records as pending, one
negative-control-only, and no authorization to promote. Original byte
correspondence removes the need to guess whether the preserved members match
the historical artifacts, but independent scope/binding adjudication and
explicit authorized review remain separate (and incomplete). The local
verification registry is not written by any of these commands.
