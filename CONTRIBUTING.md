# Contributing

Thank you for helping make scientific work easier to discover and verify.

## Before submitting

- Search the registries to avoid duplicate entries.
- Prefer primary sources and stable URLs.
- Check that the project or result is within the library's interdisciplinary scope.
- Do not describe a claim as proven, verified, or reproduced unless the corresponding evidence is linked and its scope is clear.

## Repository submissions

Add repository records to `registry/repositories.json`. Include:
- A stable ID (lowercase, hyphen-separated).
- Canonical repository URL and owner.
- Short description in English and Greek when possible.
- Research areas and resource type.
- License, if confirmed; otherwise use `unknown`.
- Status and date last checked.
- Primary project or paper links.

A candidate entry means only that the resource was found and merits inspection.

## Discovery submissions

Add discovery records to `registry/discoveries.json` only for specific scientific claims. Include the exact statement, assumptions, primary sources, artifacts, evidence categories, current status, and known limitations.

Separate:
- what the authors claim;
- what the artifacts demonstrate;
- what independent reviewers have checked;
- what remains uncertain.

## Quality and style

- Keep language factual and neutral.
- Preserve uncertainty and dissent.
- Never fabricate citations, dates, licenses, review outcomes, or AI contribution.
- Use ISO dates (`YYYY-MM-DD`).
- Keep English and Greek descriptions aligned in meaning, not necessarily word-for-word.
- Do not upload copyrighted papers or datasets without permission; link to the lawful source instead.
- Never commit secrets, credentials, personal data, or unsafe executable payloads.

## Corrections

Open an issue or pull request with the source supporting the correction. Do not silently erase a material dispute or a withdrawn result; preserve its history.

## Review

Submissions may be checked for source validity, schema consistency, duplication, and whether the stated status is supported. Inclusion is not endorsement.
