# Methodology

## 1. Purpose and limits

The Library is an evidence index and navigable map of scientific knowledge. It is not a journal, peer-review body, proof assistant, or authority that certifies truth. Inclusion means that a record is considered relevant to the scope; it is not endorsement.

The Library preserves traceable relationships among scientific claims, publications, repositories, datasets, code, experiments, proofs, reviews, replications, corrections, and disputes.

## 2. Record types

- **Repository:** a codebase, dataset host, benchmark, formal library, platform, or research infrastructure.
- **Paper:** a preprint, journal article, conference paper, report, thesis, or other scholarly document.
- **Claim:** one precise scientific statement with a defined scope, assumptions, and source.
- **Artifact:** code, data, proof, notebook, model, or experimental material.
- **Experiment:** a documented procedure and its observed outcome.
- **Review:** an assessment by an identified reviewer or group, with scope, date, and evidence.
- **Relation:** a sourced, typed relationship between two registered entities.

A repository can be useful without containing a novel discovery. Do not create a claim record merely because a repository exists. Do not infer a paper's claims from a repository description.

## 3. Separate status dimensions

Do not use one generic "verified" status. Record these independently:

### Publication status
`unknown`, `preprint`, `peer_reviewed`, `corrected`, `retracted`, `withdrawn`.

### Record status
`candidate`, `under_review`, `reviewed`, `disputed`, `superseded`, `rejected`.

This describes the Library's record workflow, not the truth of the claim.

### Artifact availability
`unknown`, `available`, `partially_available`, `unavailable`, `access_restricted`.

### Formal verification
`not_assessed`, `not_formally_verified`, `formally_verified`, `failed`. A formal verification record must identify the exact proposition, formal system, dependencies, assumptions, and checked artifact.

### Independent review
`not_recorded`, `in_progress`, `completed_supportive`, `completed_critical`, `mixed`. Identify the reviewer, their independence, scope, date, and report.

### Independent reproduction
`not_recorded`, `in_progress`, `successful`, `partial`, `failed`, `not_applicable`. Record the reproducing party, environment, inputs, procedure, and output.

### Dispute and correction
Record substantive challenges, corrections, withdrawals, and responses as dated events. Do not silently overwrite the historical record.

Peer review does not prove correctness. A formal proof verifies a formal statement under its assumptions; it does not automatically establish that the formalization captures the intended physical or empirical claim. Artifact availability is not reproduction.

## 4. Source hierarchy

Prefer:
1. Primary paper, author manuscript, official project page, or original data release.
2. Original code, dataset, proof, notebook, or experimental artifact.
3. Official journal, conference, institutional, or maintainer statements.
4. Independent technical analyses, reviews, and replications.
5. Reputable secondary reporting for context, never as the sole support for a technical claim when primary sources are available.

A repository README is useful for discovery but is not independent validation. Record the exact source and the specific point it supports.

## 5. Repository assessment

For each repository, inspect:
- canonical URL, owner, public/private status, and archived state;
- purpose, actual contents, maintenance, releases, and documentation;
- primary papers and the relationship between the paper and code;
- license at the correct scope: code, data, documentation, model weights, and third-party components;
- installation and reproduction instructions;
- datasets, access restrictions, and terms of use;
- execution, dependency, and security risks.

Public visibility is not an open-source license. Use `unknown` until a license is confirmed. Use `mixed` or a scoped component list when different materials have different terms. Do not infer that a dataset is freely reusable because its loader or code is open.

Never run untrusted research code merely to catalogue it. Any execution must be isolated, authorized, and separately documented.

## 6. Claims and evidence

A claim record should contain:
- stable ID and concise title;
- exact claim as stated by the source, without strengthening it;
- scope, assumptions, definitions, and relevant mathematical/physical setting;
- first public date, if established;
- primary sources and artifacts;
- separate evidence dimensions;
- known limitations and competing results;
- dated status history.

Evidence records must say what the source supports. A paper supports the fact that its authors made a claim; it is not automatically independent confirmation of that claim.

## 7. Knowledge graph relations

Every relation must have:
- a stable unique ID;
- subject and object IDs that exist in `entities.json`;
- a controlled predicate;
- at least one source URL;
- a short basis explaining why the relationship is recorded.

Suggested predicates include `reports`, `accompanies`, `implements`, `uses_dataset`, `provides_verification_material_for`, `supports`, `challenges`, `corrects`, `reproduces`, and `supersedes`.

The predicate defines the meaning. `provides_verification_material_for` does not mean `independently_reproduced`.

## 8. Dates and maintenance

Use ISO dates (`YYYY-MM-DD`). Include `last_checked` for mutable sources. Re-check stale entries before making current claims. Preserve historical status changes and corrections with sources. Do not rewrite an old record as though the new information had always been known.

## 9. Privacy, security, and cost

Do not commit secrets, credentials, personal data, private datasets, or unsafe executable payloads. Respect copyright, licenses, dataset terms, and access controls. Link to lawful sources rather than copying restricted materials.

The core catalogue must remain maintainable with free tools and without paid API keys or cloud services. Optional integrations must be replaceable and non-essential.

## 10. Current case study

The AlphaEvolve 4×4 complex-matrix case study distinguishes a paper claim, official research repositories, and author-provided verification material from independent reproduction. The Library has not executed the notebook or independently verified the result. See `docs/case-studies/alphaevolve-4x4-complex-matrix-multiplication.md`.
