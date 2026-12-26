# Conditional ATG / unit-distance bridge (nine-point candidate)

This is one [generic candidate](atg-unit-distance-bridge-claim.json), with an exact
[metadata mapping](atg-unit-distance-bridge-source-metadata.json) and
[archived report](atg-unit-distance-bridge-report.json). It is not a new
mathematical discovery claim, a scientific verification record, or a full
verification of either manuscript.

## Primary sources and distinct publication identities

- OpenAI, [Arithmetic tensor geometry](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex),
  December 11, 2026 edition, manuscript title date December 9. The source mapping
  records the observed TeX Git blob identifier
  `0a77d073455e0aad605714aed0fc009598b633a6` and the relevant introduction,
  planar spectral-functional/two-error theorem and lower-bound corollary.
- OpenAI, [Planar Point Sets with Many Unit Distances](https://cdn.openai.com/pdf/74c24085-19b0-4534-9c90-465b8e29ad73/unit-distance-proof.pdf),
  May 20, 2026 primary manuscript. The number-field norm/projection construction
  motivates this finite example; the full existence theorem is not checked.

No exact DOI or arXiv version identity has been confirmed for these two linked
manuscripts. In particular, the separately published unit-distance remarks are
not the primary OpenAI proof. The current Library manual bibliography profile
requires a DOI or exact arXiv version; neither source has been assigned an
invented bibliographic identity or a DISCOVERED queue status. The candidate
uses the existing generic claim schema with explicit primary-manuscript links.

The [openai/math repository root LICENSE](https://github.com/openai/math/blob/main/LICENSE)
declares Apache-2.0 (observed Git blob `261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64`);
this is an observed repository declaration, not a paper-specific rights determination here. The
metadata-only mapping has no raw source binary SHA-256, and the original source
binary bytes were not retained or rechecked. No external paper text/PDF, data,
or upstream code is included. The only copied bytes are the exact original
AXIOM research metadata and report produced for this local case.

## Actual independent source-direct replay

The exact clean AXIOM #93 merge is
`42c5bb3ed5c2951b4b512cdc5416faf65612e0da`, tree
`88093875ee9b232dd5ac7ff34dee054b648edf0d`.
The merged replay source SHA-256 is
`4d4c7822027454ece2fe6700069cad5f17a4c12c0643adb04cf5803cc80d477c`.
The metadata hash is
`9ee5626546ab41cb9c4fe29adf45e743b7444b34311291d78fbeb0f4405fa6e9`
(4275 bytes); the archived report hash is
`f9432aa3a2d6944cae597230361cff9b54748199fbf09d6be02df76ad7436f26`
(6730 bytes). An actual independent Library caller checked all 117 native
source files against their Git blobs, verified the origins of the native
modules and invoked the pinned replay from outside the source checkout using
an isolated CPython 3.12.16 source-direct interpreter with existing
dependencies. Exit 0, stdout 6730 bytes, identical to the exact archived
report. The checkout remained clean. This is not a fresh installation or an
attestation of the interpreter/dependency environment.

| Recorded scope | Outcome |
| --- | --- |
| Native formal polynomial residual identity | ACCEPTED |
| Native wrong mixed coefficient and dropped-residual formal negatives | REJECTED, REJECTED; both exact witnesses |
| Three corrupted native coefficient-map certificates | All three refused by independent native verifier |
| Independent finite grid (36 pairs, both conjugate roots) | 12 identical unit edges; conditional wire weight 12; max grouped local dimension 16 |
| Selected sparse flattening ranks | 4, 16, 4096 for cuts {0}, {4}, {0,2,4,6,8} |
| Relaxed real r in [-2,2], omitting the root premises | INCONCLUSIVE; original unreduced squared distance ranges [1/2,5] |

The root relation and elementary irrationality argument are separate
mathematical premises. The native verifier only checks the formal residual
identity; the finite graph and cut arithmetic are not native certificate
outcomes. The independent Library test computes the integer coefficient map,
grid adjacency and literal binary tensor supports for the three archived
cuts. It checks both formal negative witnesses and the corrected coarse
interval with exact rationals. A negative witness at unrestricted r is not a
refutation at a root of r²=2. When r²=2 is omitted, the unreduced norm at
da=db=1 must be 1+r+r²/2, not the quotient-reduced 2+r. Completeness of the
full ATG theorem or unit-distance theorem, general number-field invariance,
and any physical interpretation are outside this result. The three independent
Library tests ran successfully from the exact fixture bytes using an in-memory
read-only harness; the ordinary file-based tests are the separate CI gate.

From an authorized current Library checkout:

```sh
python -B scripts/candidate_intake.py inspect examples/manual-bibliography/atg-unit-distance-bridge-claim.json
python -B -m unittest discover -s tests -p test_atg_unit_distance_candidate.py -v
```

Actual AXIOM replay instructions are retained at the [exact merged checkpoint](https://github.com/e-gnatakis/AXIOM/blob/42c5bb3ed5c2951b4b512cdc5416faf65612e0da/research/atg-unit-distance-bridge/README.md).
The generic candidate intake remains UNREVIEWED / NOT_PERFORMED. This stage
does not publish the artifacts in the catalog or mutate any canonical record;
the separate exact archived evidence and actual source-direct replay are not a
promotion of the candidate. No new license grant is made; these authored
new files are outside the current [limited license grant](../../LICENSE-SCOPE.md).
