# Methodology

## 1. Purpose

The catalogue is an evidence index, not an authority that certifies truth. Its job is to preserve traceable information about research claims, artifacts, and the checks those artifacts have undergone.

## 2. Two distinct record types

### Repository records
Describe a codebase, dataset, benchmark, laboratory, or research infrastructure. A repository may be useful without containing a novel scientific discovery.

### Discovery records
Describe a specific scientific claim or result. A discovery record must identify the claim precisely and link to the paper or primary announcement and, where available, its supporting artifacts.

Do not create a discovery record merely because a repository exists.

## 3. Evidence categories

Record evidence independently; do not collapse these categories into one score.

- **Announcement:** an institution, team, or author publicly describes a result.
- **Preprint/manuscript:** a scholarly manuscript is publicly available; publication status is separate.
- **Artifact available:** code, data, proof, or experimental materials are accessible.
- **Formalized:** a result has a machine-checkable formal representation. State exactly what theorem or component is formalized.
- **Independently reviewed:** reviewers outside the originating team have examined the work. Record identity/affiliation when public, scope, date, and outcome.
- **Reproduced:** an independent party has reproduced a stated result under documented conditions.
- **Peer reviewed:** a journal or conference review process has accepted the work. This does not imply universal correctness.
- **Disputed/corrected/withdrawn:** preserve the dispute, correction, or withdrawal and link to the source.

Formal verification does not by itself establish that the formal statement captures the intended real-world claim, that assumptions are appropriate, or that empirical evidence is sound.

## 4. Suggested lifecycle statuses

Use one primary status, plus separate evidence fields:

- `candidate` — discovered, not yet checked.
- `announced` — a public claim exists; underlying evidence not yet assessed.
- `preprint` — manuscript available, publication not established.
- `artifact_available` — supporting artifact located.
- `under_review` — a review is explicitly underway.
- `formally_verified` — the relevant formal statement has been machine-checked; scope must be described.
- `independently_reviewed` — independent review completed; include its conclusion.
- `reproduced` — independent reproduction documented.
- `peer_reviewed` — peer-reviewed publication confirmed.
- `disputed` — substantive unresolved dispute exists.
- `corrected` — a correction has been issued.
- `withdrawn` — the work or claim has been withdrawn.
- `unknown` — status cannot currently be established.

These statuses are not a simple ladder. A result can be peer-reviewed and later corrected or disputed. Preserve dated status history rather than overwriting important events.

## 5. Source hierarchy

Prefer, in order where applicable:

1. The paper, author manuscript, or official project page.
2. The original code, data, proof, or experiment artifact.
3. Official review, journal, conference, or institutional statements.
4. Independent technical analyses and replications.
5. Reputable secondary reporting for context, not as sole support for a technical claim.

A GitHub README is useful for discovering a project but is not independent validation of its claims.

## 6. Minimum discovery entry

A discovery should include:
- Stable ID and concise title.
- Exact claim, with scope and assumptions.
- Field(s) and date first made public.
- Authors/team and their stated AI contribution, if known.
- Primary sources and artifact links.
- Current status and dated status history.
- What has and has not been verified.
- Known limitations, corrections, and disputes.

Use `unknown` rather than guessing. Distinguish the authors' description of AI involvement from independently established contribution.

## 7. Repository review checklist

For each candidate, check:
- URL resolves and repository identity matches.
- Owner and project description.
- License and reuse restrictions.
- Recent activity and archived/deprecated state.
- Documentation, releases, code, data, and reproducibility instructions.
- Whether scientific claims are linked to papers or primary sources.
- Security and execution risks before running code.

Never run untrusted research code merely to catalogue it.

## 8. Dates and maintenance

Use ISO 8601 dates (`YYYY-MM-DD`) and UTC timestamps where time matters. Record `last_checked` for mutable sources. Re-check stale entries before making current claims.

## 9. Neutrality and corrections

Do not rank discoveries by hype, institution, model provider, or popularity. Include negative results and failed replications. If an entry is wrong, correct it transparently while preserving a dated note of the change.

## 10. Scope of this initial release

The initial repository list is a set of candidates for review. It is not a curated endorsement list. The discoveries registry is intentionally empty until individual claims have been checked against primary evidence.
