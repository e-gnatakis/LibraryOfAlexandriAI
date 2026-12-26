# Exact rational affine-family evidence association

These four fixed archived source/bundle/report associations use the standalone AXIOM verifier at clean stable revision [74bee4ef592f15a0f480b071bbdd8b8ba3519d34](https://github.com/e-gnatakis/AXIOM/tree/74bee4ef592f15a0f480b071bbdd8b8ba3519d34), tree `e7cfd130a239ba1206e67d232cbd82a5284b0ad3` (#69). The actual verifier rechecks the native proof against the exact original literal source; it does not rerun synthesis or authenticate producer metadata. Source, bundle, archived independent verification report, six schema digests and backend source tree are pinned in the [independently frozen association](frozen-association.json) SHA-256 `2240c42b875d4aea887a95605b6e159cec51a442072f6532b6e69fd9b365dc5d`.

| Original literal claim | Independently verified bundle kind | Original claim outcome |
|---|---|---|
| `nullity-two-refutes-unique` (UNIQUE) | BASIS_VERIFIED, complete affine family of dimension 2 | REJECTED |
| `nullity-two` (CONSISTENT) | BASIS_VERIFIED, complete affine family of dimension 2 | ACCEPTED |
| `nullity-two` (CONSISTENT), valid alternate basis | BASIS_VERIFIED, different coordinates of same family | ACCEPTED |
| `dual-inconsistent` (INCONSISTENT) | INCONSISTENT_VERIFIED, exact dual; no family | ACCEPTED |

The first two literal source claims have the same A,b but distinct original claim values/IDs and raw hashes. **The alternate bundle is bound to the exact CONSISTENT source**, not to the false UNIQUE source. Do not transplant even a mathematically valid certificate across literal source claims.

## Independent rational check

The 3×4 system over rationals is

```
 x1 +       (1/2)x3 + x4 = 2
      2x2 +      x3 - x4 = 4
 x1 + 2x2 + (3/2)x3      = 6
```

The third row is the first plus the second, and the leading two-by-two minor has determinant 2. Rank is exactly 2 and nullity 4−2=2. Direct substitution yields the particular solution x₀=(2,2,0,0) and independent kernel columns n₁=(−1/2,−1/2,1,0), n₂=(−1,1/2,0,1). The entire solution family is x=x₀+s·n₁+t·n₂ for rational s,t. Thus uniqueness of the exact original UNIQUE statement is false. Consistency of the separate original CONSISTENT statement is true. Its alternate x₀′=x₀+n₁ and N′ columns n₁+n₂ and 2n₁−n₂ give the same complete family since the change-of-basis determinant is −3. The independently produced alternate artifact bytes and verification report are different, not merely another ID for the same certificate.

The separate incompatible 3×2 system has rows (1,2), (1/2,1), (0,1) and RHS (2,2,1). Its rational dual y=(−1/2,1,0) satisfies yᵀA=(0,0), yᵀb=1. It establishes inconsistency, not a solution family. These are elementary exact finite formal examples, neither empirical nor novel scientific claims, numerical conditioning assessments or a general solver-completeness result.

## Actual inspect and verify

```sh
python -B scripts/formal_affine_bundle.py export
python -B scripts/formal_affine_bundle.py verify --axiom-source /path/to/clean-axiom-74bee4ef
```

[Export](association.json) SHA-256 `f5d048679b10e938f23d5392023bba9a829fda5bf5f7378d98afb2b73d60373a` validates exact archived bytes/pins, the independent rational oracle and the unchanged empty canonical snapshot, but does not execute AXIOM. `verify` checks the exact clean backend revision/tree and six original schemas, verifies every local archived byte against its original backend path, then executes the actual standalone `axiom.affine_bundle` verifier. Actual [recheck](actual-recheck.json) SHA-256 `2510e299aaaa86a496418cb7a24e87d5a8f5939d60eb3d877c59ab7086ddb3f5` includes all four exact verification bytes matched:

- false UNIQUE report `300599cb2b70d510a62348f53e604dcd49e973fc79a0a1f2558990a15869cfd5`
- CONSISTENT report `7b03fe05cddf78e20d5684d6191bab1b19f388c174ef0e19b6804c4535c4fe28`
- alternate CONSISTENT report `41240bc5bf7a3a61f4ce28f8ea3beac44a432abc7f42819c4c04f5a9a485a645`
- INCONSISTENT dual report `202337af8fd47b5b21d29a7d1d8c2b7ac6f36aeef55b453000ad29ab06e6db74`

Five actual verifier-negative controls failed closed: mathematically related but different source matrix, valid proof for different literal original claim with repinned outer metadata, alternate CONSISTENT bundle submitted for the false UNIQUE source, repinned false original-source disposition (canonical encoding and consistent false metadata, rejected by independent disposition), and altered basis with updated canonical embedded assertion/evidence/report/outer digests (rejected at independent nested matrix evidence binding). No producer synthesis replay or authenticated provenance is claimed. This is a fixed local formal evidence association, **not** a common CVR export, scientific review, new graph claim or canonical admission. No arbitrary backend or incoming paths from bundle content are supported.

```sh
python -B -m unittest discover -s tests -p test_formal_affine_bundle.py -v
```
