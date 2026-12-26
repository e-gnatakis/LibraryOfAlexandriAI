# Finite N0 additive squared-distance distortion (candidate)

This separate [generic candidate](alpoge-n0-planar-distortion-claim.json)
and [exact project-generated report](alpoge-n0-planar-distortion-report.json)
follow the [N0 exact planar obstruction candidate](alpoge-n0-planar-obstruction-candidate.md).
They do not change the prior claim or register a canonical verification.
The five labelled source points and all ten squared distances are frozen in
the existing [prior exact report](alpoge-n0-planar-obstruction-report.json),
SHA-256 `4950e201dd7ba93a5f64ce119da602c6af7d998ee5d6536d909a1318c8670983`.
No external source text, manuscript, external code or data is newly archived.
No new license grant; these files remain outside the [limited license grant](../../LICENSE-SCOPE.md).

Let `delta(q)` be the maximum absolute difference, over all ten labelled
pairs, between the planar squared distances for a placement q in R² and
those of the exact five-point N0 source. The candidate bounds the attained
minimum:

**1/6 < min delta(q) ≤ 791/2500.**

This is absolute additive error on squared distances, in original units,
not relative distortion, ordinary distance error or a graph-preservation
metric. The bounds are not claimed optimal, and no new mathematical
novelty, physics, whole ATG theorem or RH/GRH verification is asserted.

## Independent exact replay and analytical scope

AXIOM #96 merged `1ae396664a7f68888ee3c225811d56149ef99f48`, tree
`bf47a7020b3e6e3994a4c70af0bee81610473216`. Replay script SHA-256
`cb39f878c228831341f25a983e08b9ac0ed4d24c3502aab418bd9101d9c44b1a`;
report 9681 bytes SHA-256
`9d94ad8b0f6c46d97959337811ba546071ea25882bb07d33685a0f008184fc50`.
An independent Library caller checked all 117 actual native source files
against Git blobs in a clean checkout of this exact merged commit and tree,
used the unchanged existing Library N0 report as the input, and ran the
pinned source-direct Python replay in an isolated interpreter from outside
the source checkout. Exit 0, stdout 9681 bytes exactly matched the report,
with the checkout still clean. No interpreter attestation or fresh
installation is asserted.

Independent finite arithmetic reconstructs the anchored Gram by
polarization and the centered Gram using C = I-J/5. On the sum-zero space
H parametrized by x=(-sum(y),y), the centered original Gram B restricts to
G2/2 while the norm restricts to I+J4. The two exact shifted forms retain
leading principal minors:

| Form | Leading principal minors | LDL pivot signs |
|---|---|---|
| 250 G2 - 127(I+J4) | 1246, 10509387, -28025032, -110328795 | +,+,-,+ |
| 500 G2 - 157(I+J4) | 2686, 45700947, 5666917428, 69937132005 | +,+,+,+ |

The signs imply three eigenvalues of B above 254/1000 and four above
157/1000 on H. A centered planar Gram B' has rank at most two on H; its
nullspace contains a two-dimensional subspace U. U intersects the
three-dimensional higher spectral subspace. Hence trace of B on U exceeds
411/1000. Write P for the orthogonal projector onto U. Then trace(P)=2,
its squared Frobenius norm is 2, and the sum of squares of its diagonal
entries is at least 4/5. For the zero-diagonal error matrix E of squared
distances, B'-B=-CEC/2, PC=P and PB'=0. The absolute trace bound is
sqrt(6) times delta, since the twenty off-diagonal entries each have
absolute value at most delta and the squared off-diagonal norm of P is
at most 6/5. Exact comparison 6*411²=1013526>1000000 gives delta>1/6.

For the explicit upper witness, divide the planar coordinates (0,0),
(-123,111), (221,365), (33,161), (422,-8) by 100. Independent integer
arithmetic on all ten pairs gives largest absolute residual numerator
3164 over 10000, or 791/2500. It fails the tighter proposed upper 31/100.
Anchoring q0=0, the nonempty upper sublevel bounds all remaining point
norms and is closed; it is compact, so the minimum is attained and the
strict lower bound applies to the minimum rather than merely each
placement.

The exact matrix-rank/determinant checks are native AXIOM **only**: eight
signed-minor/full-rank cases are ACCEPTED, the false rank-three assertion
is REJECTED, and corrupted or missing evidence is INCONCLUSIVE. The
centering, inertia, spectral subspace, projector trace, compactness and
planar witness arguments are separate mathematics. Generic intake remains
UNREVIEWED / NOT_PERFORMED. No canonical claim admission or scientific
truth is established.

From a trusted current Library checkout:

```sh
python -B scripts/candidate_intake.py inspect examples/manual-bibliography/alpoge-n0-planar-distortion-claim.json
python -B -m unittest discover -s tests -p test_alpoge_n0_distortion_candidate.py -v
```

[Exact AXIOM replay instructions](https://github.com/e-gnatakis/AXIOM/blob/1ae396664a7f68888ee3c225811d56149ef99f48/research/atg-n0-planar-distortion/README.md).
