# Verify the frozen NOAA evidence

From the repository root, with the original registry and files present, run

```sh
python -B scripts/noaa_evidence.py export noaa-marine-co2-decade-contrast > dossier.json
python -B scripts/noaa_evidence.py verify noaa-marine-co2-decade-contrast dossier.json
python -B scripts/analyze_noaa_co2_decades.py | cmp - data/noaa-co2/result.json
```

The first two commands require the two CSV files and result.json to match
the registered artifacts. They check the original graph snapshot and
report input pins. They work without EXP-019/020 archives. The third
command separately reproduces the calculation.

The generic export_claim_evidence.py command remains the historical
snapshot comparator used in frozen research packets. Its success alone
cannot establish that NOAA files are present. Use noaa_evidence.py for
this stricter check. A new registry snapshot requires a reviewed update.
No independent replication or scientific admission is performed.
