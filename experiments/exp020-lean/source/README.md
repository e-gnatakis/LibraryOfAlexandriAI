# EXP-020-G · From the DeepMind release to the Lean theorem

On 21 December 2026 in Athens (20 December UTC) the [source job](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/50686918092/job/156404999310) compared the [published F₂ archive](https://github.com/google-deepmind/alphatensor/blob/1949163da3bef7e3eb268a3ac015fd1c2dbfc767/algorithms/factorizations_f2.npz)
with the [two EXP-001 fixtures](../../../docs/experiments/EXP-001-alphatensor-rank47-reproduction.md)
and the [archived EXP-020-F challenge](../evidence/50685170744/bilinear/project/Challenge.lean).
The [result](result.json) records the digests and counts. All 47 terms matched in order.

## What matched

1. The [reader](../../../scripts/exp020_source.py) checks the SHA-256 of the entire NPZ before opening the ZIP. It selects only `4,4,4.npy`, checks its length and digest and accepts one fixed numeric header. The payload contains 2,256 little-endian signed 64-bit integers in C order, with 450 ones and 1,806 zeros. No pickle or upstream code runs.
2. The axes are factor, coordinate, term. Each of the catalog JSON and ProofXiv text fixtures stores terms first within each factor. Reordering those axes and supplying the reviewed header reproduces all 18,176 uncompressed bytes separately for each fixture. This comparison preserves term order. It does not compare the text files directly to a compressed ZIP.
3. For term t the bit at position p is the value at coordinate p, term t. The [upstream notebook](https://github.com/google-deepmind/alphatensor/blob/1949163da3bef7e3eb268a3ac015fd1c2dbfc767/algorithms/explore_factorizations.ipynb) uses the transposed output convention. Lean reads C(i,j) at bit 4j+i. Only the two row-major Python verifiers transpose W. Both checks passed across 4,096 tensor coefficients and 256 basis pairs. Misreading W as row-major gives 48 wrong basis products.
4. Substituting these 47 mask triples into the reviewed [template](../bilinear/Proof.lean.in) reproduces the archived challenge and solution exactly. AXIOM checks the reconstructed module against the original project and recorded outcome.

An exchange of two terms preserves the tensor but changes the ordered input. The [regression tests](../../../tests/test_exp020_source.py) require the source comparison to reject that exchange and a one-bit alteration. Offline tests reconstruct the member from fixtures. Only the full comparison below reads the upstream archive.

## Reproduce from the Library root

Use Python 3.11 or later and a fresh temporary directory. For the last command install [AXIOM at a0b7d4b](https://github.com/e-gnatakis/AXIOM/tree/a0b7d4be11619bdba513dfaa20dcc74d994832b5) in a virtual environment. The historical producer revision stays fixed in the command.

```sh
work=$(mktemp -d)
curl --fail --location --retry 3 \
  https://raw.githubusercontent.com/google-deepmind/alphatensor/1949163da3bef7e3eb268a3ac015fd1c2dbfc767/algorithms/factorizations_f2.npz \
  --output "$work/factorizations_f2.npz"
python3 scripts/exp020_source.py "$work/factorizations_f2.npz" \
  --check --emit-challenge "$work/Generated.lean"
root=experiments/exp020-lean
sample=$root/evidence/50685170744/bilinear
axiom-lean-recheck "$sample/record.json" "$sample/adapter.json" "$sample/project" \
  --library-claim claim-exp020-f-bilinear-f2 --bindings "$root/bilinear/lean-bindings.json" \
  --source-commit 09aee57b35063f24cc9282076df51de8452b51bb --expect-status ACCEPTED \
  --report-sha256 17d7e4690eae5238d82486e80ba8f3d9f3511d1c19d09b4f42c26a7567be0b83 --reconstructed-challenge "$work/Generated.lean"
```

The [workflow](../../../.github/workflows/exp020-lean.yml) runs the source audit separately from the fresh Lean checks. AXIOM's offline comparison checks consistency and the recorded status. The proof covers the fixed masks. Parsing, source provenance and translation into Lean remain outside that proof. This experiment assesses neither the other members of the archive nor rank optimality.

## Credit

AlphaTensor by Fawzi et al., [Nature (2022)](https://doi.org/10.1038/s41586-022-05172-4).
© 2022 DeepMind Technologies Limited. The [upstream README](https://github.com/google-deepmind/alphatensor/blob/1949163da3bef7e3eb268a3ac015fd1c2dbfc767/README.md)
identifies Apache 2.0 for software and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for other material. This check retrieves the original archive at runtime. Separate redistribution terms for the third-party extractions remain under review.
