# Methodology

## 1. Purpose

The Library is an evidence index and a navigable map of scientific knowledge, not an authority that certifies truth. It preserves traceable relationships among claims, publications, repositories, datasets, code, experiments, proofs, reviews, and corrections.

## 2. Record types

- Repository: a codebase, dataset, benchmark, laboratory, or research infrastructure.
- Paper: a preprint, article, report, thesis, or other scholarly document.
- Claim/discovery: one precise scientific statement with scope and assumptions.
- Artifact: code, data, proof, notebook, model, or experimental material.
- Experiment/replication: a documented procedure and its observed outcome.
- Review: an assessment by an identified reviewer or group, with scope and date.
- Relation: a sourced link between two registered entities.

A repository can be useful without containing a novel discovery. Do not create a discovery record merely because a repository exists.

## 3. Evidence dimensions

Keep these dimensions independent:
- Publication: announcement, preprint, peer-reviewed publication, correction, withdrawal.
- Artifact availability: code/data/proof/notebook located and accessible.
- Formal verification: a specific formal statement checked by a proof assistant; state the theorem and assumptions.
- Independent review: a reviewer outside the originating team examined a defined scope.
- Independent reproduction: another party reproduced a stated result under documented conditions.
- Empirical validation: experimental or observational support, including methods and uncertainty.
- Dispute/correction: a substantive challenge, correction, or withdrawal.

Do not compress these into one verified flag or score. Peer review does not prove correctness; a formal proof does not validate whether the formal statement captures the intended real-world claim.

## 4. Lifecycle status

Use one primary status for the claim, then record evidence dimensions separately:
- candidate — found, not yet assessed.
- announced — a public claim exists.
- preprint — a manuscript is publicly available; publication status is not established.
- artifact_available — at least one supporting artifact is located.
- under_review — a review is explicitly underway.
- formally_verified — the stated formal result has been machine-checked within a described scope.
- independently_reviewed — independent review completed and recorded.
- reproduced — independent reproduction documented.
- peer_reviewed — peer-reviewed publication confirmed.
- disputed — a substantive unresolved dispute exists.
- corrected — a correction has been issued.
- withdrawn — the work or claim has been withdrawn.
- unknown — current status cannot be established.

These are not a simple ladder. A peer-reviewed result can later be corrected or disputed. Preserve dated status history.

## 5. Source hierarchy

Prefer: (1) primary paper, author manuscript, or official project page; (2) original code, data, proof, notebook, or experiment artifact; (3) official journal/conference/institutional statements; (4) independent technical analyses and replications; (5) reputable secondary reporting for context, not as sole support for technical claims.

A repository README is useful for discovery but is not independent validation.

## 6. Relationships and knowledge graph

Every relation must have a stable ID; subject and object that exist in entities.json; a controlled predicate such as reports, accompanies, implements, uses_dataset, provides_verification_material_for, supports, challenges, corrects, or supersedes; at least one source URL; and a basis explaining why the relationship is recorded.

A relation means only what its predicate says. provides_verification_material_for does not mean independently_reproduced.

## 7. Repository review

For each candidate, check canonical URL, owner, public/private status, archived state, license at the correct scope (repository, code, data, documentation, model weights), recent activity, documentation, releases, code, datasets, reproduction instructions, primary sources, and execution/security risks.

Public availability is not proof of an open-source license. Use unknown until the license is confirmed. Record mixed or file-specific licenses explicitly. Never run untrusted research code merely to catalogue it.

## 8. Minimum discovery entry

Include a stable ID, bilingual title, exact claim, scope/assumptions, fields, first public date, contributors and stated AI role (if known), primary sources, artifacts, independent evidence dimensions, limitations, and dated status history.

Distinguish the authors' description of AI involvement from independently established contribution.

## 9. Dates, maintenance, and corrections

Use ISO dates (YYYY-MM-DD). Record last_checked for mutable sources. Re-check stale entries before making current claims. Preserve negative results, failed replications, corrections, and disputes with dated sources; do not silently erase material history.

## 10. Privacy, security, and cost

Do not commit secrets, credentials, personal data, private datasets, or unsafe executable payloads. Do not run external code in automated validation. The core catalogue must remain maintainable with free tools and without paid API keys or cloud services.

## 11. Initial case study

The AlphaEvolve 4×4 complex-matrix entry demonstrates the distinction between a paper claim, an official repository, an author-provided verification notebook, and independent reproduction. The notebook is linked but has not been run by the Library. See docs/case-studies/alphaevolve-4x4-matrix-multiplication.md.
