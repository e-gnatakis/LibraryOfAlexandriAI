# Conditional finite N0 lattice / planar geometry comparison

One [generic candidate](alpoge-n0-planar-obstruction-claim.json), with exact
[project-generated source metadata](alpoge-n0-planar-obstruction-source-metadata.json)
and [archived project-generated report](alpoge-n0-planar-obstruction-report.json).
This is a fixed finite dimensional obstruction, not a discovery claim or
verification of either entire mathematical development.

## Source and scope

The illustrative Hermitian lattice comes from Michael O. Rubinstein's
[outline v1.5.15, 11 December 2026](https://github.com/mrubinst/alpoge-claude-rh-explained/blob/012038c8a91a873fe0e3b610a8113ab2eba1e9e6/rh-outline.tex#L1639-L1673),
Appendix A.6 (A.27), lines 1639–1643 and 1672, observed Git blob
`c5640a3e204825afd013f87c9756063ccc0cbd35`. The exposition is not the
original Alpöge RH/GRH proof. The
[Dec 11 ATG manuscript](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L125-L193)
uses fixed Euclidean-plane spatial placement, observed Git blob
`0a77d073455e0aad605714aed0fc009598b633a6`. The cited line ranges were
independently inspected; the complete manuscript bytes were not locally
retained or hashed, and no whole-source or identity authentication is claimed.
No raw manuscript text, PDFs, upstream code or external evidence bytes are
archived. No DOI or arXiv-version identity is invented. These new authored
files remain outside the [limited license grant](../../LICENSE-SCOPE.md).

## Independent exact replay and finite arithmetic

AXIOM #94 merged commit `96af1ba9774158ae03ee2ee2cfad27008aa82675`,
tree `5aa245a81c9af4dff225da8019183115b9a9bed0`.
The original metadata (2721 bytes) SHA-256 is
`d4eba295237093cb6f0906f641e81fa35f29082a9529d2b15be447c56743f34c`;
the 6575-byte report SHA-256 is
`4950e201dd7ba93a5f64ce119da602c6af7d998ee5d6536d909a1318c8670983`.
Both are exact unmodified bytes from the merged repository; the independent
Library caller checked all 117 native source files against Git blobs and
executed the pinned replay in an isolated source-direct interpreter from a
clean checkout of the exact merged tree. Exit 0; stdout was byte-identical
to the archived report. This was not a fresh environment build or
interpreter attestation.

For the five points 0, e1, omega e1, e2, omega e2 in the source model, the
ten distances recover a doubled anchored Gram matrix by polarization. Its
leading principal minors are 6, 207, 138 and 529. Exact rank 4 rules out
preserving all ten distances in R², whose Gram rank is at most 2. A
three-point restriction has rank 2; the split rank-two Hermitian control
also has real rank 4. Thus the obstruction is not specific to non-split
lattices. A projected, distance-changing or higher-dimensional model is
outside this result.

An independent Library test derives the Gram from exact ring arithmetic,
checks the distances by polarization, and bounds the four integer
coordinates for doubled squared norm at most 6 using diagonal cofactors
of the positive matrix. It exhausts 440 nonzero vectors in that box and
obtains minimum squared norm 3, 12 shortest vectors, six distinct antipodal
complex directions, and frame identity 9I. The producer's separate
225-pair norm-ball enumeration gives the same minimum; the failed initial
minimum-2 estimate remains recorded. Neither result verifies an analytic
theta lift or the full lattice classification.

| Native matrix rank only | Recorded status |
|---|---|
| N0 real rank 4 | ACCEPTED |
| False N0 rank 2 | REJECTED, verified rank 4 |
| N0 three-point restriction rank 2 | ACCEPTED |
| Split Hermitian real rank 4 | ACCEPTED |
| Corrupt or missing rank evidence (each) | INCONCLUSIVE |

The actual NOEMA source-literal gate reported MATCH for the seven scoped
reporting statements and 43 bound JSON path expectations on exact merged
AXIOM source bytes. This is a recipient communication-integrity guard,
not a new proof, independent scientific review or source authentication.
The generic intake remains UNREVIEWED / NOT_PERFORMED independently of the
archived replay. No scientific graph or canonical registry entry changes.
No physical theory, whole ATG theorem or RH/GRH verification is asserted.

From a trusted current Library checkout:

```sh
python -B scripts/candidate_intake.py inspect examples/manual-bibliography/alpoge-n0-planar-obstruction-claim.json
python -B -m unittest discover -s tests -p test_alpoge_n0_candidate.py -v
```

Actual upstream replay instructions: [exact AXIOM merge](https://github.com/e-gnatakis/AXIOM/blob/96af1ba9774158ae03ee2ee2cfad27008aa82675/research/atg-alpoge-n0-bridge/README.md).
