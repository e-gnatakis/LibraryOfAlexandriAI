# Count-catcher: one bounded author-repository regression

The existing [manual bibliography note](count-catcher-v1.json) records official [arXiv:2610.36196v1](https://arxiv.org/abs/2610.36196v1) metadata. That note is discovery only; it is not an API observation or a scientific claim. This separate [scoped candidate](count-catcher-nohint-claim.json) concerns exactly one author repository regression, not the preprint's main results.

The author repository exact revision [d2f6db13e111292fb5f9981f4d4b4184ab6bfcb8](https://github.com/leansolving/count-catcher/tree/d2f6db13e111292fb5f9981f4d4b4184ab6bfcb8) has a named nohint test in [CountValid.lean](https://github.com/leansolving/count-catcher/blob/d2f6db13e111292fb5f9981f4d4b4184ab6bfcb8/lean/test/CountValid.lean), an exact concrete [nohint.cnf](https://github.com/leansolving/count-catcher/blob/d2f6db13e111292fb5f9981f4d4b4184ab6bfcb8/lean/test/data/nohint.cnf), and separate [CountValid.out](https://github.com/leansolving/count-catcher/blob/d2f6db13e111292fb5f9981f4d4b4184ab6bfcb8/lean/test/expected/CountValid.out) declaring the expected 196 over eight variables. The [author manifest](https://github.com/leansolving/count-catcher/blob/d2f6db13e111292fb5f9981f4d4b4184ab6bfcb8/MANIFEST) separately pins each raw file; all three digests were independently observed. The code [Apache-2.0 LICENSE](https://github.com/leansolving/count-catcher/blob/d2f6db13e111292fb5f9981f4d4b4184ab6bfcb8/LICENSE) and [NOTICE](https://github.com/leansolving/count-catcher/blob/d2f6db13e111292fb5f9981f4d4b4184ab6bfcb8/NOTICE) were separately inspected; they are not blanket rights for unrelated paper text or dependencies. The preprint has a distinct arXiv-only distribution license. No upstream code, raw CNF, expected output, source certificates or full text are committed or executed here.

## Exact scoped replay

Reviewed [AXIOM #87](https://github.com/e-gnatakis/AXIOM/pull/87), merged at `769298f1f62d152e0a15272c619dd417f3be1e3d`, archives actual complete bitmask enumeration, independent inclusion-exclusion and existing native finite-integer grid checks. Exact [report](count-catcher-nohint-report.json) SHA-256 `3e2e77366d9c6893963e90bda0c72846663f005c0d22f655b0274c6a4c8817df` records 8 variables, 3 clauses, 256 total assignments and exactly 196 satisfying. The independent inclusion-exclusion counts 80−22+2 excluded assignments. Native grid counts 196 applicable and satisfying with a tautological conclusion; ACCEPTED alone is not a count theorem. A separate native comparator accepts 196 and rejects adjacent 197, with exact counterexample 196.

Actual independent Library caller replay on 26 December 2026: the two official raw author inputs at the exact revision returned HTTP 200 in separate one-shot requests, 41 bytes SHA-256 `057234d33bca330de7bcb272010633a339159fc178177d541f6b1f579fe9d4be` and 1,679 bytes SHA-256 `e61901b87cebd6a494c9ec3ee239eef1af9a465d7f20a920fb73d4f2cdd582a6`. The exact clean AXIOM merged checkout ran the reviewed **self-authored** replay script; the complete report bytes matched its archive. Raw author inputs stayed local and were not committed.

```sh
python -B scripts/manual_bibliography.py examples/manual-bibliography/count-catcher-v1.json
python -B scripts/candidate_intake.py inspect examples/manual-bibliography/count-catcher-nohint-claim.json
python -B -m unittest discover -s tests -p test_count_catcher_manual_candidate.py -v
```

The generic intake remains UNREVIEWED / NOT_PERFORMED. Offline Library tests independently recheck the archived arithmetic, native report digests, exact source and authority scope; they do not fetch raw inputs or run the upstream tool. For actual rerun follow the [reviewed replay notes](https://github.com/e-gnatakis/AXIOM/blob/769298f1f62d152e0a15272c619dd417f3be1e3d/research/count-catcher-nohint-replay/README.md) using the separately acquired exact source inputs under applicable terms.

No CPOG/LRAT verification, native Lean theorem replay, competition or Latin-square count reproduction, whole-paper or tool verification, authenticated producer, scientific review, canonical admission or registry mutation is represented.
