# Integrated local acceptance journey

This is one real bounded local user/agent journey, not a percentage of scientific or commercial completion. It checks the fixed trusted local source profiles and runs actual commands/sockets in one invocation.

From the trusted matching checkout:

```sh
python -m venv .venv
# Activate the virtual environment before installing:
python -m pip install -r requirements-ci.txt
python -B scripts/local_acceptance.py
```

The test creates a temporary private **synthetic** candidate fixture outside the checkout, starts a loopback-only server, then runs the existing intake, review and owner discovery commands. It cleans up the temporary directory and shuts down the server. It never uses a network source other than its own loopback server, never alters registry/graph bytes and never admits a canonical record. Existing pinned source reports and research packets are regenerated, not treated as new scientific evidence.

## Actual acceptance evidence and crosswalk

The exact [frozen targets](frozen-targets.json) SHA-256 `079300be6510f7f9e34a3e162673164a23fc142196a8779f80f0ef9f1900fa8e` predate implementation. The actual [development global-runtime result](global-local-result.json) SHA-256 `c9c8defa6c7d2b84f97968c6c0a5fdef4e1255031998857b5c4d3cbd34b56b10` was produced on Python 3.12.16 with jsonschema 4.26.0. All nine bounded capabilities in that actual run passed:

| Local capability | Executed evidence |
|---|---|
| Safe human Explorer delivery | Actual GET and exact SHA-256 parity over all 128 explicitly allowlisted assets; loopback bind |
| Agent claim/graph/impact/compare/license | Five live HTTP, independent client and CLI byte-equivalent queries against prior fixed pins |
| Historical candidate discovery and scoped evidence | Both exact browser JSON exports regenerated and fetched over HTTP, preserving original bytes |
| Private local contribution workflow | Actual submit → synthetic changes-requested decision → append synthetic deferred decision → owner search; nine open obligations, no canonical authority, six private/forbidden routes denied (404) |
| Portable local research evidence | Two exact archived NOAA and Palmer packet exports/receipts, actual descriptive local replay, 13 and 18 artifact bodies; no AXIOM replay in these packet checks |
| New empirical evidence and source history | Six scoped report bytes regenerated: CODATA rounding, Palmer flipper lengths, USGS reported depths, and actual recorded no drift plus two synthetic controls |
| Registry and graph integrity | Exact registry JSON-file digests before/after, zero canonical records |

The actual independent fresh environment setup separately created a Python 3.12.16 virtual environment and installed the requirement jsonschema 4.26.0, with observed dependencies attrs 26.1.0, jsonschema-specifications 2025.9.1, referencing 0.37.0, rpds-py 2026.12.2, typing-extensions 4.16.0. **The acceptance invocation in that development virtual environment was NOT_RUN**: automatic permission review timed out twice before execution. The successful global-runtime report is not represented as a cold-venv run. The new CI gate executes the exact journey inside the fresh Explorer virtual environment and retains the machine-readable output as a build artifact; the other real Chrome tests still run. Subsequently, actual GitHub CI [51904477516](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/51904477516), exact PR #91 head `40aab589a4919ce5649e9aeef05f154e114eef4c`, job `160475303002` step 15, executed the integrated journey in a fresh Python 3.15.3/jsonschema 4.26.0 environment and actual Chrome at widths 1280/390/320; step 16 uploaded the report. The [artifact 17894898729](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/51904477516/artifacts/17894898729) was independently retrieved: ZIP 3,114 bytes SHA-256 `cd7bc44cb42ad2a5e4db3831d1126f75226f1c58425b3fab787b7a11ef3e60a1`, report JSON 7,593 bytes SHA-256 `4a66e52614b971651038bfe24f05b82bd67f0e01ce923ce7251b9594500ce5e6`. All nine executed capabilities passed; all non-environment fields exactly match the earlier global report, including six NOT_RUN gates. The local permission-blocked invocation remains NOT_RUN; the separate GitHub cold result is actual and successful. No source download or actual scientific review is performed by this command.

## What this does not establish

- Actual browser interaction is separate real Chrome CI, not this HTTP journey. The prior [#90 exact CI](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/51903396147) ran desktop/mobile navigation; full accessibility and assistive-technology review remain open.
- No live source refetch, full official CODATA table recheck or independent scientific source authentication here. Source versions and limits remain explicit. Only the existing local pinned source cases are replayed.
- AXIOM or Lean backend reexecution is handled by separate actual workflows, not the packet archive checks. Independent scientific review and canonical binding remain unresolved.
- No public deployment, hosted auth, production security assessment, real reviewer trust/authentication, full data/third-party rights, or project license/contribution reuse decision. No graph-wide claim/locator coverage or catalog completeness claim.

Every item is scoped. The machine report separates executed `PASS` checks from named `not_run` gates; there is no aggregate completion number.

## Current v0.2 acceptance target

The later cross-project evidence view adds three exact allowlisted assets and changes the Explorer index link. The original #91 v0.1 frozen target and archived result above remain unchanged, as do the prior candidate and claim exports. The current command uses the separate [v0.2 target](frozen-targets-v02.json) SHA-256 `ee9455ab41922076da3c9d698e133dd681ba2d152307d173feb4acc4b5489d9d`, requiring 131 exact allowed assets and an additional HTTP/CLI catalog parity check. It reports `LIBRARY-LOCAL-ACCEPTANCE/0.2`, not a replacement for the historical v0.1 acceptance artifact. The historical safe manifest is preserved under `examples/safe-launcher/asset-manifest-v01-historical.json`; to replay v0.1 use the exact adopted #91 checkout. Browser execution and fresh backend replay remain separately tested, not implied by the local acceptance command.

The actual [v0.2 development global-runtime result](global-local-result-v02.json) SHA-256 `bec7d40f6f9f5798532c0ae58555ae5937e40997b59dabd059e2e8f760869131` records 10 executed PASS checks and six explicit NOT_RUNs. Fresh-vendor/backend and browser behavior remain independent of this local run; the exact candidate CI must execute its separate browser and backend steps.

## Current v0.3 acceptance target

The graph keyboard and textual-selection correction changes exactly three allowed graph assets, without adding routes or changing the 131 asset count. The current [v0.3 target](frozen-targets-v03.json) SHA-256 `cfefc678c60032af4e8b2c2c85f4c6a9da4b1deff4311b32c4f5350965d048c1` keeps the v0.2 cross-project export and all other expected outputs unchanged. The manifest SHA-256 is `272a0291141d1361a77ae91ae38f2978e61c4133213935a3bf2d729dc4765bc5`. The current command emits `LIBRARY-LOCAL-ACCEPTANCE/0.3`. Both older targets and archived reports remain intact, with the older v0.2 manifest retained as `examples/safe-launcher/asset-manifest-v02-historical.json`. To replay v0.2 use the adopted #96 checkout. New graph keyboard/reflow browser coverage is separate; no claim of full accessibility or screen-reader review.

The actual [v0.3 development global-runtime result](global-local-result-v03.json) SHA-256 `f4cc777fc9db49fe453db29bed9da5d00cc4e05f2ea9d2fbe2628738e88e6acc` records 10 executed PASS checks, six explicit NOT_RUNs, and unchanged original result pins. The browser test is required separately in CI; local Chrome was unavailable and was not claimed.

## Current v0.4 acceptance target

The Evidence Review accessibility/integrity correction changes three review assets and allows just one existing pinned NOEMA association README that had a broken local navigation link. The [v0.4 target](frozen-targets-v04.json) SHA-256 `aa214b5d4e1f48d4c93b63a2710acfe743551d4ed85aebfea096b84dcb5f3291` requires 132 allowed assets and manifest SHA-256 `bc5b560e9e43fd8f19e835c6a9aacbe5c45891dd8b665290090316afe1bab003`; all other expected outputs remain unchanged. Current format is `LIBRARY-LOCAL-ACCEPTANCE/0.4`. Historical v0.1–0.3 targets/results remain intact, with the old v0.3 manifest retained as `examples/safe-launcher/asset-manifest-v03-historical.json`. To replay v0.3 use exact adopted #97. Browser checks remain separate.

The actual [v0.4 development global-runtime result](global-local-result-v04.json) SHA-256 `68762dd75b63af68e9dee4e511bacb28d37e76d65729cf5d7970fa1a41108149` records 10 executed PASS checks and six explicit NOT_RUNs. Local Chrome remains unavailable, so the exact candidate's new browser controls and source link navigation must execute in CI independently.

The v0.5 target adds the research candidate catalog snapshot to the local
journey, requiring exact equality of live loopback HTTP bytes and CLI output.
The prior v0.4 target and archived result are unchanged. The actual local
acceptance v0.5 run passed all eleven checks, including 135 allowlisted assets,
no canonical mutation, and the new catalog export. No browser execution is
claimed by the acceptance command.

## Historical v0.6 acceptance target

The Stefan–Boltzmann catalog attachment expands the pinned candidate view to six bibliographic identities, five claims and seven archived scoped reports. The [v0.6 frozen target](frozen-targets-v06.json) SHA-256 `206b7eb29b09cb75a5545a7e6ecb5752540d15070502eaa21b9621f6ff8dfec6` retains 135 allowlisted assets; the manifest SHA-256 is `dd442a2f4cd7ab73eca2c6041baf28586335f7b8110926396742bd288d39d660`. Historical v0.5 target, report and manifest remain unchanged (manifest copied to `examples/safe-launcher/asset-manifest-v05-historical.json`).

Actual global-runtime [v0.6 result](global-local-result-v06.json) SHA-256 `36a5818049ebdd25fffb30eace82c031e7984a6ad44fc6cf1407784b93b036c0` ran on Python 3.12.16 and jsonschema 4.26.0: 11 executed PASS checks, six explicitly NOT_RUN gates. Actual loopback catalog/CLI parity passed, with canonical count zero. Local browser test could not launch because the Chromium wrapper's binary was missing; actual browser acceptance remains a separate CI gate. No new backend replay, source authentication or scientific approval is implied.

## Historical v0.7 acceptance target

The ATG attachment expands the pinned candidate view to six bibliographic identities, six claims and eight archived scoped reports. The [v0.7 target](frozen-targets-v07.json) SHA-256 `3582719c972ea342d191dee62468dd1ca70f88d86128ef06ca67efca388506e7`, catalog manifest `ab7b205f03cd0a3450a9512e65407fc35707f5d21d88c82e5c7b1379910bbb55`, snapshot `b26a39b398617c826aa59a790c34c67c03afd938cf69e2e2269b223c576be242` and 135-asset safe manifest `6ba2a3289a4e68978c873cf9c11271df48e987122acacd9ac76274dded0a9144` are pinned. The v0.6 target/result bytes are preserved; its catalog and safe manifests are preserved as `examples/research-candidate-catalog-v06-historical.json` and `examples/safe-launcher/asset-manifest-v06-historical.json`. To reproduce the historical v0.6 presentation and joined Stefan command, use exact Library merge `8d409891b0e9f82ef079500d8e0eb955859a29aa` (#115). The v0.7 `scripts/stefan_replay.py` emitted presentation_acceptance_version 0.7 with updated presentation pins/counts only; its pinned AXIOM #92 backend, source-integrity checks, actual source replay and per-case evidence pins remain unchanged.

Actual [v0.7 global-runtime acceptance](global-local-result-v07.json) SHA-256 `87ff74e2aabe2b57c54d098ab87b999eda380b6efab4cc38aabb3ba8845fc2b5` ran Python 3.12.16 and jsonschema 4.26.0: eleven PASS checks and six explicit NOT_RUN gates, exact loopback/CLI parity and zero canonical records. Separately, the actual joined Stefan command ran successfully against the pinned source with the v0.7 presentation, yielding receipt SHA-256 `380970523dc3f174e94daa65acb0b504dcde3e94367a4113c231fa86e43d0e95`. This is not a backend replay of the ATG case by the catalog, and the historical acceptance command's backend NOT_RUN gate has not been silently changed. Actual browser acceptance remains its separate CI gate.

## Historical v0.8 acceptance target

The finite Alpöge N0 comparison expands the catalog to six bibliographic identities, seven generic claims and nine archived scoped reports. The [v0.8 frozen target](frozen-targets-v08.json) SHA-256 `7416302154cc2e10c3b80eed59ac6c4f1bf65c627f44c6bb060d63e881d21a50`, catalog manifest `028790c8f7e43c71d820f9b16fa31e0bf1e2a89c7fdf00cb9574b3484623761a`, snapshot `1ddda7e852a8879fe48002d1790afd1d7b89a3c20b56c00317e80d259f9ec0f4` (64654 bytes), and unchanged 135-asset allowlist manifest `1e2be381b265f2a0bfa1d7775f9d61ec6c365486fd2b9e8ac1003b09d711b6fc` are pinned. The v0.7 manifests are preserved exactly as `examples/research-candidate-catalog-v07-historical.json` and `examples/safe-launcher/asset-manifest-v07-historical.json`; the former v0.7 snapshot, code and joined replay are available at Library merge `432c1e5b9db3f85aaf8c254a722fdb9b472d2b` (#117). The v0.7 frozen target and result are unchanged.

Actual [v0.8 global-runtime acceptance](global-local-result-v08.json) SHA-256 `be1c8a41de117c0930fee054d0c9112c4b6f5c103ac70153cc57e6cebf597700` ran Python 3.12.16 and jsonschema 4.26.0, with eleven PASS checks and six explicit NOT_RUN gates. Actual joined Stefan replay against the original unchanged pinned AXIOM #92 backend passed with v0.8 presentation, receipt SHA-256 `30b743db593724f1516888a3cb226c8b6bc947720ac44c033932cb70de59cef5`. Catalog presentation does not replay the N0 or Stefan reports. Local browser execution was attempted but the installed Chromium wrapper lacked its actual browser binary; actual three-width browser acceptance remains a separate CI gate. No scientific review, canonical admission, or public hosting is inferred.

## Current v0.9 acceptance target

The separate finite N0 distortion candidate expands the catalog to six bibliographic identities, eight generic claims and ten distinct archived report entries. The exact predecessor N0 report remains an evidence reference in the new candidate and the single archived report of the existing N0 obstruction row; no duplicate report path is added. The [v0.9 frozen target](frozen-targets-v09.json) SHA-256 `10cb5fa3ef4a059140ee8cc34d01b4cb281556f33a3df726c7a3e3f7d4e4ca28`, catalog manifest `05b2b31e081ddf01d3060383371f216c1c2334212208692372592e5fc9371973`, snapshot `b93647c267ee3daee0cfc5649a0a7607e3d11e7886d8fd1f308d24b42f3f2168` (69940 bytes), and unchanged 135-asset allowlist manifest `6bf172f46b0c50b37c3dfd7ec21374636685a86abafcda8e3c46aaa6fec13da2` are pinned. The v0.8 manifests are preserved exactly as `examples/research-candidate-catalog-v08-historical.json` and `examples/safe-launcher/asset-manifest-v08-historical.json`; the former snapshot, code and joined replay are available at Library merge `b397525bd4eac854894d1ee493a2418547066d40` (#119). The v0.8 frozen target and result are unchanged.

Actual [v0.9 global-runtime acceptance](global-local-result-v09.json) SHA-256 `b1b4fdf154776173acc24bc4bca2ef4e23624fb7da06e39b4af02d3ad9ffa2b0` ran Python 3.12.16 and jsonschema 4.26.0, with eleven PASS checks and six explicit NOT_RUN gates. Actual joined Stefan replay against the original unchanged pinned AXIOM #92 backend passed with v0.9 presentation, receipt SHA-256 `37a6a2bc7c6087df0f3d56b05f0591243bdbadea9722ab0ae7b6d596ddb15410`. Catalog presentation does not replay the N0 distortion or Stefan reports. Local browser execution was attempted against the exact loopback snapshot but the installed Chromium wrapper lacked its actual browser binary; actual three-width browser acceptance remains a separate CI gate. No scientific review, canonical admission, or public hosting is inferred.
