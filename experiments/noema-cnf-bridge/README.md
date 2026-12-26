# Typed NOEMA report communication and independent AXIOM CNF replay

These three existing public formal examples connect the three projects in a fixed, noncanonical evidence association. NOEMA carries a typed report with declared source/actor/speaker/scope; AXIOM independently checks exact propositional Boolean source assertions and explicit evidence; the Library retains the source, communicated reports and independent verification outcomes. A report that says a proof was accepted is not the proof. Neither declaration agreement nor a digest establishes actual source or actor identity, authority, scientific truth or canonical admission.

## Exact source and scope

The original public NOEMA author fixture [`author-cases.json`](https://github.com/e-gnatakis/Noema/blob/413270487310634c2c24d9b63a0551e69674e589/experiments/cnf-report-contract-01/author-cases.json) SHA-256 `fe0c6406fe5e16f94d5652d8980d59b92ffe98feeb5c2c689fbf11134a5ef4b1` is from stable #84 revision `413270487310634c2c24d9b63a0551e69674e589`, tree `489bce59d3b784d5d69203d29830c024a310d223`. The exact public fixture's base `wire`, `prior`, `schema`, `manifest` and `bound_json` strings are extracted as original bytes; the normalized expected object is canonically encoded, not an additional authored carrier. The original source reports identify AXIOM revision `6ca11167393fe84235fe2476d69704e01b4cdd9d`. Exact same source/evidence/report bytes are preserved in the actual stable [AXIOM #72 independent receiver](https://github.com/e-gnatakis/AXIOM/blob/fcf13f69b413bb4c86bcdd75d8444732afc055a0/docs/NOEMA_CNF_REPLAY_0.1.md) revision `fcf13f69b413bb4c86bcdd75d8444732afc055a0`, tree `9f016a2bf03fb8ff74ff97e60c5ea501c71f2b0b`.

The [independent frozen association](frozen-association.json) SHA-256 `cdbe0e630e469eb1f3fd63e867eb35bb5105507701a8243f005fb44773c72f40` pins both original exact source revisions, public source fixture, upstream receiver oracle, extracted native/ordinary carrier bytes and actual three source/evidence/report bodies plus native assertion/evidence schemas. All were checkpointed before implementation. The exact wire SHA-256 is `71edf25af6e8cf589a25a0ae6007c8e766e83fe1ab7983b0ace5bc8f5c312080`; manifest `0f90b6555945553f1753b53fdce6968117d25b3e5838b32523b0ab90d4c1c924`; bound carrier `b15fa1622ec626e1630804628d7a31797941d2224259a7262ecd9840cbb38520`. No private transcript, hidden reasoning, invented declaration, new actor authentication or automatic scientific approval is involved.

| Original literal UNSAT assertion | Actual independent AXIOM result | Separate exhaustive two-variable source check |
|---|---|---|
| `distributed-contradiction` | ACCEPTED, resolution proof of stated UNSAT with 3 steps | No satisfying assignments |
| `satisfiable` | REJECTED, concrete assignment refutes stated UNSAT | x=false, y=true is sole satisfying assignment |
| `invented-resolvent` | INCONCLUSIVE, submitted resolvent differs from exact resolution | x=false, y=true is sole satisfying assignment; this separate finite source check does not upgrade the submitted failed proof |

Independently, the four clauses of the first formula exclude all four Boolean assignments; resolving on x yields y and ¬y, then resolving on y gives the empty clause. In the latter two formulas (x∨y)∧¬x, x=false,y=true satisfies both. The failed resolution incorrectly declares empty clause rather than [y]. It remains a nonproof, not a received refutation or a proof of anything. NOEMA's literal projection includes 17 report fields and the communication disposition, not independently established evidence. The AXIOM bound JSON receiver does **not** validate native wire; the exact separate NOEMA native codec does.

## Inspect or actually replay

```sh
python -B scripts/noema_cnf_association.py export
python -B scripts/noema_cnf_association.py verify --noema-source /path/to/clean-noema-41327048 --axiom-source /path/to/clean-axiom-fcf13f69
```

[Export](association.json) SHA-256 `02df478b51bd0c2434b8587727c2bbacb39ec1a199a998b3962f69a70760a8d6` checks exact authored/archive bytes, complete 17 literal field equality, declared attribution equality, preserved empty canonical snapshot and the independent finite source truth-table oracle. It does not execute the native codec or actual AXIOM backend. `verify` checks both exact clean source trees and original artifact files, executes actual NOEMA native and bound JSON CLI decoding with and without provided raw reports (full normalized bytes equal and recorded comparison MATCH), then actually executes the independently sourced AXIOM `verify_bound` in-process. The [actual recheck](actual-recheck.json) SHA-256 `e4f4d40f61cd53d03762adcdb2501f94bd49c65bd9bf2bdc00bb480a2ac283fe` includes the actual receiver result digest `eecc64daf955b12bc1206694782f3165b7dd9e375e840e0cf02eff09fe56cf7b`, byte-identical to frozen upstream result, native acceptance/refutation/nonproof statuses distinct and `native_codec_validated=false` on that receiver report. The separate NOEMA normalized output SHA-256 is `392326342baf03e3581be55b610cfc826897f5c7a955229c3529b05e85717dd4`.

Five actual negative controls reject malformed native input, coherent wrong communicated operation count, repinned actor mismatch, repinned wrong literal assertion and coordinated repinned false native report. For coherent count/report controls, the actual native resolution verifier is monitored and required to run before rejection; actor and wrong source pin mismatch reject before native replay. Separate offline tests reject repinned source/projection/actor/nonproof modifications with frozen metadata. All cases remain noncanonical. No new CVR, graph relation, arbitrary backend/report, source/speaker/actor identity authentication, scientific truth or general translator/language superiority is claimed.

```sh
python -B -m unittest discover -s tests -p test_noema_cnf_association.py -v
```
