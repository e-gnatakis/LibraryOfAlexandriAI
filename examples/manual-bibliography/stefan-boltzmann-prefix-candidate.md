# Conditional Stefan–Boltzmann displayed-prefix check (CODATA 2022)

This is one [manual bibliography observation](codata2022-stefan-bibliography.json), one distinct [scoped candidate](stefan-boltzmann-prefix-claim.json), and a recorded exact replay. The CODATA paper supplies a stated formula and displayed decimal prefix; the case tests a consequence of that formula and premises, not the physical law, a measurement or the entire article.

## Sources and scope

- Peter J. Mohr, David B. Newell, Barry N. Taylor and Eite Tiesinga, [2022 CODATA report](https://doi.org/10.1063/5.0279860), J. Phys. Chem. Ref. Data 54, 033105, online 2025-09-16, Table XXXII printed page 033105-44 ([NIST-hosted source](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf#page=44)): conditional formula and exact displayed prefix.
- [CGPM 26 Resolution 1](https://doi.org/10.59161/CGPM2018RES1E), 2018, effective 2019-05-20: exact SI numerical constants and units.
- [DLMF section 4.24](https://dlmf.nist.gov/4.24) v1.2.9 released 2026-12-15, equations E3 and E15: named analytic premises.

Official source text was inspected through the web, not retained as exact raw binary bytes. The source formula, constants, analytic identities and monotonicity remain explicit premises; native AXIOM does not verify the physical law, transcendental identities, source semantics or source identity. The [archived source mapping](stefan-boltzmann-prefix-source-metadata.json) is metadata only (SHA-256 `e60de5e06435c58a71d1081cb77985754eeac908caf47b6722b5f0db1bfd2ee0`), not a binary source pin. No article PDF, full table, external raw data, upstream implementation or protected source text is archived.

The frozen conditional formula is sigma=2*pi^5*k^4/(15*h^3*c^2), with h=662607015/10^42 J s, k=1380649/10^29 J/K, c=299792458 m/s. The pre-computation positive, adjacent false and coarse variants were frozen with 12+1 and 4+1 alternating series terms at 1/5 and 1/239. Exact endpoints establish a prefix, not a rounded decimal.

## Actual independent Library caller replay

[AXIOM #92](https://github.com/e-gnatakis/AXIOM/pull/92) merged at `aa6dd5fa90c30fc007edadfdd718fcf741e561ec`, tree `216367842b00250ecdb903f9518955be0d355f3a`. On 26 December 2026 the Library caller independently checked the exact clean detached merged source revision and tree, using an already installed reviewed AXIOM 0.1.0 receiver on CPython 3.12.16 and executing the pinned replay from outside that source checkout. Both source metadata and expected report bytes matched their pins before execution. Actual exit 0, stdout 5575 bytes, byte-for-byte identical to the exact [archived report](stefan-boltzmann-prefix-report.json), SHA-256 `cd19771b0b80c5f31d3ae88a9b705839ad13053861094aedf36ea789631bf2cd`. The source checkout was clean before and after the replay; no source retrieval or raw third-party data was involved.

| Conditional physical statement | Outcome |
| --- | --- |
| 5670374419/10^17 < sigma < 5670374420/10^17 W m^-2 K^-4 | ACCEPTED |
| Deliberately adjacent higher interval 5670374420/10^17 < sigma < 5670374421/10^17 | REJECTED via tight upper bound |
| Same positive prefix using only 3 < pi < 4 | INCONCLUSIVE |

Native universal outcomes are distinct: tight lower/upper ACCEPTED; adjacent-lower and coarse lower/upper REJECTED, with five independent certificate validations and five repinned tamper refusals. The native coarse universal rejections do not refute actual pi. The independent Library offline test recomputes exact rational partial sums, coefficient and endpoint margins, verifies the physical/native status separation, source/report pins, scope and false controls. Retain the report bytes without JSON reserialization (large exact integers).

From an authorized current Library checkout:

```sh
python -B scripts/manual_bibliography.py examples/manual-bibliography/codata2022-stefan-bibliography.json
python -B scripts/candidate_intake.py inspect examples/manual-bibliography/stefan-boltzmann-prefix-claim.json
python -B -m unittest discover -s tests -p test_stefan_boltzmann_manual_candidate.py -v
```

For actual backend replay use the [reviewed AXIOM instructions](https://github.com/e-gnatakis/AXIOM/blob/aa6dd5fa90c30fc007edadfdd718fcf741e561ec/research/stefan-boltzmann-prefix/README.md) with the exact source checkpoint, metadata/report pins and authorized dependency environment.

The manual bibliography is DISCOVERED with no calculated claim. Generic intake is UNREVIEWED / NOT_PERFORMED; the separate pinned archived report and independent actual replay are not a change to intake status. No canonical registry mutation, scientific truth, independent scientific peer review or broad verification of the full article is represented. New candidate files are outside the [limited license grant](../../LICENSE-SCOPE.md); no additional license grant is made.

## Single-command joined replay and local presentation check

From the Library checkout, with an authorized clean exact AXIOM #92 checkout
(commit `aa6dd5fa90c30fc007edadfdd718fcf741e561ec`, tree
`216367842b00250ecdb903f9518955be0d355f3a`) and existing jsonschema 4.26.0:

```sh
python -I -B scripts/stefan_replay.py --axiom-source /path/to/authorized/AXIOM
```

This explicit, read-only journey runs the pinned AXIOM source directly in an
isolated interpreter, from a temporary directory outside both repositories.
It refuses hidden Git index flags and independently checks the exact 117
tracked source/schema files (835327 bytes), including their Git blob IDs,
before and after actual execution. Unexpected files/directories, including
ignored caches, and source symlinks are refused. It checks module origins, exact
replay/report/source pins, byte-identical actual
stdout and refusal of a re-pinned altered source mapping. It runs the existing
three independent Library semantic tests, checks the exact catalog and actual
loopback snapshot, verifies four raw artifact routes are denied, and checks
that the canonical registry and Git checkout remain unchanged. The command
prints a PASS receipt only on complete success (exit 0); a missing, dirty or
wrong checkout or unavailable prerequisites is BLOCKED (exit 3); an artifact,
execution or presentation mismatch is FAILED (exit 2). Neither failure emits
a success receipt. The command does not install dependencies, fetch external
sources, execute a browser, authenticate source identity, or authorize scientific
truth/canonical admission. It is not the previous installed-wheel replay or a
fresh-install test. The separate historical v0.6 local acceptance report still
correctly marks AXIOM backend reexecution NOT_RUN. These new paths do not expand
the limited license grant.

The joined command now checks the explicit current v0.7 presentation pins and records that version. See [local acceptance history](../local-acceptance/README.md#historical-v06-acceptance-target) for the exact v0.6 reproduction checkout. The AXIOM #92 backend and case-specific artifact pins remain unchanged.
