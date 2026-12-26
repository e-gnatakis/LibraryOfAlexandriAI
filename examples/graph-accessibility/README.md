# Focused knowledge graph usability audit

This is a bounded local usability repair, not an accessibility certification. The prior graph implementation replaced its SVG and inspector markup after selecting an entity, so keyboard activation removed the focused element without moving focus to its replacement. Its clear-path button disabled itself while focused. Dimmed SVG nodes remained tab stops but lost most visual visibility; the graph count was not a live status. Selecting a related entity outside the current filter caused the renderer to discard the selection. The graph error recovery still pointed at an unrestricted HTTP server, and the Explorer README used an obsolete Evidence Review URL.

The same real registry (69 entities and 35 sourced relations) now supports a labelled native textual picker over exactly the currently matching entities. An explicit open action focuses the inspector heading. Keyboard and pointer node/relationship/path activation use the same path; an explicit related or path selection outside the filter clears the filter to make that selected entity visible. When a filter hides the selected entity, selection is cleared before computing any new visual dimming, so the matching graph, picker and textual inspector remain in sync on the same render. An explicitly found directed path remains separately recorded until Clear; only its currently matching nodes/edges can be shown in the filtered diagram. The inspector offers a return-to-picker button. Clear returns focus to Find evidence path. A skip link reaches graph controls, a focused dimmed node is restored to full opacity, count and path status are announced separately, and the error message directs users only to the pinned loopback launcher. No edge, source, inference, path ordering or canonical change is made.

The browser test runs the real EXP019 artifact→qmap supports and artifact→correlations contradicts recorded links, asserts exact inspector relation counts; tests native picker, keyboard Enter/Space, return/clear focus, visible focus, contrast of picker hint, graph live status and path status, exact source filtering, no horizontal page overflow and no automatic external requests. Widths 1280, 640, 390 and 320 CSS px cover desktop and narrow layouts; 640px is a reflow proxy, not actual browser zoom. Existing other-page browser suites remain mandatory. No screen-reader manual test, external accessibility review, full WCAG compliance or device certification is claimed.

Run the exact local launcher:

```sh
python -B scripts/safe_explorer.py --port 8039
# Separate shell with existing Playwright Core and Chrome:
CHROMIUM=/path/to/chrome node tests/graph-accessibility-browser.cjs
```

The current versioned integrated acceptance checks the same 131 allowed assets and original scoped outputs; only the three graph file pins changed. Full browser execution is separate from integrated offline/local acceptance.
