# CODATA displayed rounding quotient checked independently by AXIOM

This fixed noncanonical association preserves the original [Library CODATA candidate](../../examples/codata-metrology/README.md) at stable revision [aea4f42156083ac2be3b6f5edc5c075e5ac7ff56](https://github.com/e-gnatakis/LibraryOfAlexandriAI/tree/aea4f42156083ac2be3b6f5edc5c075e5ac7ff56/examples/codata-metrology), tree `a775e8dc6ef103730c8ed5576295a2bfdafec812`, and the separately developed stable AXIOM [#73 displayed-rounding checker](https://github.com/e-gnatakis/AXIOM/blob/c2360a9c933535a3c745eeb24c9c12854be10e26/docs/ROUNDING_QUOTIENT_0.1.md) `c2360a9c933535a3c745eeb24c9c12854be10e26`, tree `3a6d2521301a485d9591842fb99b710b3c6344b4`.

Credit: **NIST / CODATA 2022 adjustment.** The exact original normalized three factual numeric rows remain [here](../../examples/codata-metrology/source-values.json), SHA-256 `8bb36d6700acd5150bd36750b10b2a6a698b8e2af27993c5fb57471fabeeca1a`, byte-identical to the AXIOM caller-owned numeric source. They declare original raw ASCII table SHA-256 `77fb90e66c40db3e6eb16630bc9c88e4c7c8beddbe5e71be406f2f26e3f67e67`; that full table is not bundled and the temporary original retrieval is not available in the current environment. No refetch or recheck of the full table occurs here. The declared row/header hashes are not newly authenticated. NIST SRD compilation reuse terms may apply; no blanket public-domain or independent legal authorization. The retained three rows and exact published standard uncertainty values remain distinct from the numerical rounding model.

| Reported quantity | Display | Last displayed unit |
|---|---|---|
| electron mass | 9.1093837139e-31 kg | 1e-41 kg |
| proton mass | 1.67262192595e-27 kg | 1e-38 kg |
| proton/electron mass ratio | 1836.152673426 (dimensionless) | 1e-9 |

Use exact rational closed intervals v±d/2 around each displayed decimal value v with last printed decimal quantum d, under this numerical rounding convention. For positive mass denominators the closed quotient interval is [`334524385189000/182187674279`, `111508128397000/60729224759`] and the published displayed ratio interval [`3672305346851/2000000000`, `3672305346853/2000000000`]. Overlap witness = `3672305346851/2000000000`. Independently, the synthetic ratio 1836.152674426 gives disjoint intervals with positive gap `120050281401909/121458449518000000000`. This is displayed-number consistency only, not a probabilistic uncertainty interval, an assumption of independent measurements, an assessment of correlated adjustment, uncertainty/covariance propagation, or a new mass-ratio measurement. The synthetic altered ratio is not published data.

| Exact AXIOM assertion | Relation actually found | Status of that assertion |
|---|---|---|
| Published displayed ratio OVERLAP | OVERLAP | ACCEPTED |
| Deliberately shifted synthetic ratio OVERLAP | DISJOINT | REJECTED |
| Same shifted synthetic ratio DISJOINT | DISJOINT | ACCEPTED |

The second and third assertions concern the same altered control but opposite claims; neither changes the publisher's reported ratio. The original Library arithmetic result remains byte-identical, and original candidate **UNREVIEWED**, generic intake **NOT_PERFORMED**, five open obligations, no canonical authority. The separate AXIOM report status is not the Library candidate's review status.

## Inspect or independently recheck

```sh
python -B scripts/codata_rounding_axiom.py export
python -B scripts/codata_rounding_axiom.py verify --axiom-source /path/to/clean-axiom-c2360a9c
```

[The frozen association](frozen-association.json) SHA-256 `e026d74b5ab0ed4ecba840d5009522cb1d154ca1d24764120f3b648d2862f861` was committed before implementation and preserves exact original Library candidate/queue/source/result/freeze digests, independent rational interval expectations, original AXIOM claim/report bytes and backend tree. Offline [association](association.json) SHA-256 `560fba5e123f75dfac6df1b46e4e1fa79c27c275daf5aabe0e032b01dd4f1e90` reconstructs the original Library result and queue, recomputes rational endpoints/status/witness/gap and checks all exact report bindings and explicit no-authority flags. Export does not execute AXIOM. The actual [AXIOM recheck](actual-recheck.json) SHA-256 `bd6ef915306b9ba48f1254248f533e50c9ebbe71c147d19962762c8ec137ca9a` verifies the exact clean backend revision/tree and upstream source/report bytes, then actually invokes its independent pure `rounding_quotient.verify` method in-process for each exact claim+normalized factual source. All three native report bytes match the existing upstream reports. Four actual invalid controls (repinned incompatible unit, repinned false lexical quantum, altered normalized source with original claim pin, and synthetic control masquerading as publisher display) fail closed. Offline repinned source/status/gap/uncertainty/synthetic scope controls also reject.

No arbitrary backend/source file input, network fetch, original measurement replication, uncertainty/covariance inference, scientific truth, canonical promotion or general metrology solver claim. Original source and graph/registry/API/packet snapshots remain unchanged.

```sh
python -B -m unittest discover -s tests -p test_codata_rounding_axiom.py -v
```
