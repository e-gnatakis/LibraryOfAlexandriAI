# Open-source scientific ecosystem scan — 17 December 2026

## Purpose and scope

This is a first-pass, evidence-linked scan of public repositories and infrastructure that could strengthen the Library of AlexandriAI. It is a candidate map, not an endorsement, security audit, complete license audit, or claim that every service is permanently free. Before adopting code or redistributing data, check the exact repository revision, dependency licenses, dataset terms, API terms, and operational limits.

The Library remains free-first and provider-independent. External services should be optional sources, not single points of failure. Metadata enrichment must produce reviewable suggestions; it must not silently overwrite curated records or assert scientific truth.

## Highest-priority candidates

| Candidate | What it provides | Potential Library use | Initial disposition |
|---|---|---|---|
| [OpenAlex](https://github.com/ourresearch/OpenAlex) and [openalex-guts](https://github.com/ourresearch/openalex-guts) | Open scholarly graph connecting works, authors, institutions, sources, topics and funders; API, snapshots and open-source pipeline | Discover related works, resolve author/institution identities, enrich DOI/ORCID/ROR metadata, expand citation and topic relations | **Adopt as an optional discovery/enrichment source.** OpenAlex data is CC0; openalex-guts is MIT. Keep API/snapshot access replaceable and cache only within source terms. |
| [Crossref REST API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) | DOI-centric publisher-deposited bibliographic metadata, funding, license, ORCID/ROR and update information | Verify DOI metadata, publication dates, authors, journal, funder, license and corrections | **Adopt as a core free metadata resolver.** No sign-up is required for ordinary API use; retain the deposited-source provenance and do not treat metadata as peer review. |
| [GROBID](https://github.com/grobidOrg/grobid) | Parses scholarly PDFs into structured TEI/XML: headers, authors, affiliations, references, citation contexts, sections, figures and tables | Future local ingestion pipeline for papers and citation-context evidence; extract references for human review | **High-value integration candidate.** Apache-2.0 software; documentation CC0 and annotated data CC-BY. Run locally or as an optional service; preserve page/coordinate and extraction provenance. |
| [RO-Crate](https://github.com/ResearchObject/ro-crate) / [Workflow Run RO-Crate](https://www.researchobject.org/workflow-run-crate/) | JSON-LD packaging for research objects, files, metadata, inputs, outputs, software and workflow execution provenance | Standard export package for experiments, datasets, code, environment and result artifacts | **Adopt the standard selectively.** Apache-2.0 specification. Prototype an export for one completed experiment before changing the internal registry format. |
| [pySHACL](https://github.com/RDFLib/pySHACL) | Validates RDF graphs against SHACL constraints | Validate semantic graph constraints: allowed entity/predicate combinations, required provenance, cardinalities and identifier shapes | **Prototype as an optional validation layer.** Apache-2.0. Keep current JSON Schema and standard-library checks; do not make an RDF migration prerequisite. |
| [Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai) and [Inspect Evals](https://github.com/UKGovernmentBEIS/inspect_evals) | Open framework and catalogue for reproducible LLM evaluations, including tool use, multi-turn tasks and scoring | Evaluate AI-assisted literature triage, metadata extraction, claim-to-source matching and citation-grounding against curated test cases | **Use for a bounded evaluation pilot.** Inspect AI is MIT. Inspect Evals has its own contribution process; inspect each evaluation and dataset license before reuse. |
| [OpenAI Evals](https://github.com/openai/evals) | Open-source framework and registry for model/system evaluations | Reuse the evaluation pattern and selected compatible tests for structured extraction and evidence-grounding | **Study and selectively adapt.** Code is MIT, but dataset licenses vary; the README describes an OpenAI API-key workflow and possible API costs. Do not make paid model calls a project requirement. |
| [DataLad](https://github.com/datalad) | Distributed dataset/version management built on Git and git-annex; supports large files and reproducibility without a central service | Manage large experiment inputs and reproducible dataset snapshots without bloating Git history | **Evaluate for experiment data, not the small metadata registry.** Verify the exact component/license and storage behavior before adoption. |
| [Zenodo / InvenioRDM](https://github.com/zenodo/zenodo-rdm) | Research repository software for preserving and publishing datasets, code and other research outputs | Learn from its metadata, versioning and archival model; later support deposits or interoperable exports | **Architecture reference, not a near-term dependency.** Zenodo is CERN-operated; self-hosting is a substantial service project and the code is GPL-3.0. |

## Additional research and domain tools

- [Semantic Scholar Open Research Corpus (S2ORC)](https://github.com/allenai/s2orc): large scholarly text-mining corpus. The repository states ODC-By 1.0 and points users to the Semantic Scholar API. Treat corpus/API terms as a separate review; do not assume that open access to a paper means unrestricted reuse of its full text.
- [Semantic Scholar API license](https://api.semanticscholar.org/license/): contains use restrictions and display/attribution requirements. Do not make it a default ingestion dependency until its terms are checked against the Library's intended public redistribution and caching.
- [ROOT](https://github.com/root-project/root): CERN-origin scientific data analysis, storage and visualization ecosystem, especially relevant to high-energy physics. Useful as a domain-specific adapter or analysis reference, not a general knowledge-graph dependency.
- [SciPy](https://github.com/scipy/scipy): core scientific algorithms and numerical methods. Reuse its mature routines in reproducibility workflows rather than reimplementing standard numerical methods.
- [JupyterLab](https://github.com/jupyterlab/jupyterlab): open computational research environment. A useful execution and inspection surface for notebooks; notebooks still need pinned environments, input hashes and independent checks.
- [NASA Open-Source Catalog](https://github.com/nasa/Open-Source-Catalog): a discovery source for NASA software. Use it to find domain-specific tools, then audit each project individually.
- [PaperSeek](https://github.com/paperseek/paperseek): recent open-source literature-discovery workspace combining natural-language search planning, scholarly sources, citation expansion and review exports. Interesting as a workflow reference; audit external provider requirements, local deployment, code license and each data source before adopting.
- [OpenAlex API tutorials](https://github.com/ourresearch/openalex-api-tutorials): practical examples for building metadata queries and bibliometric workflows.
- [OpenAlex organization repositories](https://github.com/ourresearch): additional components include Unpaywall, software-impact tooling, citation utilities and an OpenAlex MCP server; assess each repository independently.

## Recommended architecture for the Library

1. **Keep the canonical registry authoritative.** External APIs and parsers create candidate patches, never automatic truth.
2. **Build source adapters behind a common interface.** Start with Crossref and OpenAlex; add arXiv and other sources as independent adapters. Store source, retrieval date, raw identifier, canonical URL, source record ID and a hash of any retained response.
3. **Separate discovery from verification.** Search results may suggest records and relations. A relation becomes curated only after its primary source and semantics are checked.
4. **Add a paper-ingestion path.** GROBID can extract metadata, references and citation contexts from legally usable local PDFs. Every extracted field should carry extraction method, source file hash, page/coordinate where available, and review status.
5. **Strengthen graph constraints incrementally.** First define allowed subject/object types for existing predicates and require source URLs plus a documented basis. Evaluate SHACL/pySHACL against a generated RDF view; keep JSON registries as the canonical store unless a tested migration is justified.
6. **Package experiments with provenance.** Prototype RO-Crate / Workflow Run RO-Crate for one completed experiment, including code revision, environment, input hashes, commands, outputs and limitations.
7. **Benchmark AI assistance.** Build a small gold set from Library records and use Inspect AI or a lightweight local test harness to measure metadata extraction precision, citation matching, unsupported-relation rate and abstention behavior. Model output must never self-certify.
8. **Keep a replaceable provider layer.** No single API, hosted LLM, database, or cloud service may be required to read, validate, export or reproduce the Library.

## Proposed implementation order

### P0 — metadata source audit and adapters
- Define a normalized metadata-source response contract.
- Implement Crossref DOI lookup and OpenAlex work/author/institution lookup as read-only scripts.
- Save raw responses only as optional, hash-pinned fixtures; never make CI depend on live APIs.
- Produce proposed patches and a diff for human approval.
- Test missing, conflicting, stale and malformed metadata.

### P1 — graph semantics and provenance
- Inventory current predicates and endpoint types.
- Add a machine-readable predicate/type compatibility table and tests.
- Require source URLs and explicit relation basis; distinguish primary evidence, repository statements, independent assessment and hypotheses.
- Generate an RDF projection and trial SHACL validation without replacing current JSON.

### P2 — paper and experiment packaging
- Test GROBID on a small set of legally reusable open papers and compare extracted references with manually checked ground truth.
- Export one completed experiment as RO-Crate / Workflow Run RO-Crate.
- Check whether DataLad adds value for large data files; do not add it to the core dependency set without a concrete use case.

### P3 — AI-assisted curation benchmark
- Create a fixed, human-reviewed evaluation set.
- Compare a baseline parser/search workflow with AI-assisted triage.
- Measure precision, recall, unsupported claims and abstentions; publish failure cases.
- Use only local/free models or explicitly approved free-tier access for routine CI.

## Risks and non-goals

- Open APIs can change, rate-limit, or introduce paid tiers; cache and adapter boundaries are essential.
- Open metadata does not imply open full text. Paper and dataset licenses must be checked independently.
- A parser's extracted citation is not proof that the cited paper supports a claim.
- Citation counts, popularity and model scores are not scientific quality measures.
- We should not copy large third-party corpora into the repository.
- We should not add heavy infrastructure before a small prototype demonstrates measurable value.
- The Library's own license and contribution policy remain unselected; this scan does not choose them.

## Source notes

The links above point to primary project repositories or official documentation where available. Key license/terms references reviewed for this scan:

- OpenAlex data license and free/paid service boundary: https://help.openalex.org/access/pricing/ and https://openalex.org/transparency
- OpenAlex pipeline code license: https://github.com/ourresearch/openalex-guts/blob/main/LICENSE
- Crossref REST API terms and metadata scope: https://www.crossref.org/documentation/retrieve-metadata/rest-api/
- GROBID code/documentation/data license split: https://github.com/grobidOrg/grobid#license
- RO-Crate specification/license: https://www.researchobject.org/ro-crate/specification.html
- pySHACL license: https://github.com/RDFLib/pySHACL
- OpenAI Evals code and dataset license distinctions: https://github.com/openai/evals/blob/main/LICENSE.md
- Semantic Scholar API terms: https://api.semanticscholar.org/license/
- S2ORC dataset license: https://github.com/allenai/s2orc
- Zenodo/InvenioRDM code and license: https://github.com/zenodo/zenodo-rdm

This scan should be refreshed before implementation because repository activity, licenses, API terms and service limits can change.
