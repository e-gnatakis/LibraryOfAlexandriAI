# Existing-profile AXIOM evidence for two normal Pearson outcomes

This is a fixed **synthetic numerical evidence association**, narrower than the Library's [bounded exact Pearson kernel](../exp019-pearson-contract/README.md). Two observed normal irrational-root outcomes from the exact adopted #99 source/result (Library commit `610fca6f372bbb870e689fe2779559d18dd6a9d4`) and one deliberately wrong adjacent higher positive bit pattern are checked with existing native AXIOM finite-rational and independent Bernstein certificate verifiers. No new verifier profile, general rounding verification, new UI, source authentication, scientific inference or canonical admission.

The independently authored [Library frozen source mapping](frozen-mapping.json) SHA-256 `3ddda5e98db7d66ad650e32555374c64139e7d1a77bc205a247d7876cfcb362f` predates the native import (commit `3632c58acc19b5cd054a229be0f9a7ab8bd2980b`). Exact original source [frozen inputs](../exp019-pearson-contract/frozen-cases.json) SHA `840fffbef10f02a60a661eacdf92609c6f0dbbc4a95bb64b236ce44e77ff4697` and [actual result](../exp019-pearson-contract/result.json) SHA `18da0e2108130fa453b2ecbd98ce7d30f762cffcba5fd44ce0b860581acd018c` are unchanged. The Library independently decodes sign, exponent and fraction fields with integer/Fraction arithmetic rather than binary64 unpacking or the original kernel. For x=[1,2,3], y=[1,1,2] and its negation, centered numerators are C=±3, Vx=6, Vy=2, with exact r²=3/4. The observed outputs are `3febb67ae8584caa` and `bfebb67ae8584caa`. These are **synthetic represented inputs**, not O1 observations.

The normal magnitude significand is M=7800463371553962, exponent −1, represented magnitude M/2^53. Its adjacent rounding midpoints are (2M±1)/2^54. Squaring positive magnitudes and multiplying by 2^108 gives integer comparisons against 3·2^106. These strict integer margins are 59404585790058263 (lower) and 2999121182373433 (upper). Subtracting 1 reduces strict positivity to integer nonnegativity. The deliberate higher adjacent magnitude `3febb67ae8584cab` has negative lower margin −2999121182373433. Sign is checked separately from midpoint magnitude.

| Native assertion | Scoped result |
|---|---|
| Positive covariance and negative covariance with positive variances (two checks) | ACCEPTED |
| Exact squared correlation 3/4 | ACCEPTED |
| Strict lower and upper midpoint margins via two degree-zero interval certificates | CERTIFICATE_VALID / ACCEPTED |
| Deliberately wrong adjacent-higher lower midpoint | CERTIFICATE_VALID / **REJECTED**, exact witness t=0, value −2999121182373434 |

The constant-polynomial ASTs encode the required integer values from exact base-2^27 limbs and powers within existing native bounds. The Library independently reconstructs all six native assertion bytes and the three constant-polynomial certificates from the original source and frozen mapping. Stable AXIOM #78 commit `f1cb8f3c49a111b9a2a037c9af8c3fca1598ef1e` tree `8ba1f0172859798c406b09c84466816c429af873`; [native manifest](native-manifest.json) SHA `26ee7aebb41f63b490784eec73a3b663a5b7b01401f936ae942613736e05f7ab` pins the exact original assertions, certificates, reports, design and schemas, without duplicating the already retained original Library inputs. Native proof/refutation validity is distinct from the original claim status. All six reports were actually replayed byte-identically against the clean stable native verifier; repinned wrong covariance sign, forged coefficient and false adjacent witness rejected. No producer certificate synthesis is run.

[Association export](association.json) SHA `260a0c9a073111c8a1940c6da2a28db38e8cf178530b55f6e942bf8f5c182041` contains actual source-case bindings and native artifact references; it does not run AXIOM. Separate [actual recheck](actual-recheck.json) SHA `9ba45fd2bd53e9835350a8a13113b7b1a7d07724a38f0e64f127ed2bfc5bd7c7` records executed native verifiers and their negative controls.

## Replay

From the Library root with its existing pinned dependencies and a clean checkout of AXIOM at the exact revision above:

```sh
python -B scripts/pearson_normal_axiom.py export | cmp - experiments/exp019-pearson-axiom/association.json
python -B scripts/pearson_normal_axiom.py verify --axiom-source /path/to/clean/AXIOM | cmp - experiments/exp019-pearson-axiom/actual-recheck.json
python -B -m unittest discover -s tests -p test_pearson_normal_axiom.py -v
```

The two observed cases are strictly inside this normal rounding bin, so no tie resolution is needed here. Subnormal, signed zero, constant/undefined, extreme-scale and arbitrary data/rounding behavior remain outside this particular AXIOM evidence. The historical EXP019 scalar discrepancy remains open: no raw historical band traces/maps were reprocessed, no causal explanation or statistical/physical claim follows, and the original candidate status and exact archived outputs remain unchanged.
