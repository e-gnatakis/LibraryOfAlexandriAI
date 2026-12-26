# Explainable local Explorer search

The browser search previously used matched record fields internally but
showed only a result headline. It now displays the actual matching field
paths for every nonempty query: for example `canonical_url`,
`external_ids.arxiv`, `evidence.url`, or `entity.id` when the mirrored
repository entity matched. These are literal field matches, not
explanations of scientific correctness. No match reason is fabricated for
an empty or unmatched query.

The [frozen real targets](frozen-targets.json) at
[9e832af](https://github.com/e-gnatakis/LibraryOfAlexandriAI/commit/9e832afa1f05c5e4c6b2d60e47532a8bacc5bfa1)
capture preexisting browser ranks and result order, with independently
calculated literal matching paths from the actual registry. New Node
tests compare the entire result order, scores and paths for five queries,
including arXiv identifier 2506.13131, title match, mirrored repository
ID, Palmer study DOI and an unknown query. The original score and order
remain unchanged.

## Targeted accessibility changes

- Keyboard skip link opens the search input; clear and result selection
  retain the expected focus behavior.
- Visible record-type label on narrow screens, descriptive search hint,
  explicit live result-count status and larger clear/filter controls.
- Darker targeted metadata, summary and match-reason text; contrast is
  measured in the actual browser against its computed backgrounds.
  Keyboard focus uses a visible dark-blue outline.
- Existing six gallery images and responsive layout remain available
  through the exact safe launcher.

The new Chrome regression checks actual field labels/order, keyboard
skip/select/clear, live count semantics, selected-result contrast
(at least 4.5:1 for the tested text samples), focus outline, mobile
filter label, all six images and no horizontal overflow at
1280/390/320 px. This is a targeted regression, not a formal accessibility
or full screen-reader conformance audit.

The existing [safe launcher](../safe-launcher/README.md) retains the
same exact 121 asset paths with refreshed pins for only the three changed
web assets. No changes were made to scientific graph, claims, API
responses or canonical registry.
