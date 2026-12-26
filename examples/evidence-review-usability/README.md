# Focused evidence review usability and integrity audit

The original browser view accepted JSON from its fetch based on a shallow format, integer count and canonical flag check. That meant altered plausible JSON could display a fabricated canonical count, flipped scoped verdict or changed independent-review obligations even though the reviewed archive was fixed. The previous safe launcher already rejected changed files; the browser now also requires the independently pinned exact unchanged snapshot bytes before accepting any of these fields. This is a fixed local archive integrity check, not source authentication, scientific review, new proof, or a security certification.

The exact [archived snapshot](../../web/evidence-review.json) stays byte-identical (43,568 bytes, SHA-256 `713b0cc588b8d52406a6d16009ef782ae9b27307c93a3e4cfab80c6bb5e3fd05`). It is still regenerated and compared in the existing Python test, with seven experimental records and zero canonical records. The browser refuses redirects, non-OK responses, unavailable hashing, more than 65,536 bytes, changed digest and unsupported format. On failure it says counts and evidence are unavailable; no archived verdict, obligation or review packet is displayed, and search/filter and exact snapshot download are disabled. The exact snapshot download uses the already verified bytes. Pending review packets remain the previously generated unsigned templates, not approval.

The view now has an evidence-search skip link, explicit status announcements, a return-to-selected-result control after evidence detail, and full readable pending-review status instead of truncating it to a generic two-line teaser. The source-bound workflow page had an existing broken local NOEMA association README link; only that exact existing README is now allowed (SHA-256 `b03ad43d0321a52305f9fd12df80a50000e44d9b0e411c8776d7e5f0cc0694b0`), not its sibling artifacts or folders.

The actual Chrome suite checks the real EXP019 rejected comparison and independent run link, EXP020 pending theorem and exact unsigned packet, full pending-review text, keyboard skip and focus-return, exact downloaded snapshot; 1280, 640, 390 and 320 CSS px, no horizontal overflow or automatic external requests. Valid-looking changed count/verdict/obligations, missing/redirected/oversized snapshots fail visibly. The source-bound suite follows the previously broken local README link and checks exact response bytes. The local HTTP suite verifies all 132 exact assets and rejects a sibling unallowlisted archive route. 640px tests narrow-layout reflow as a proxy for 1280px at 200% zoom, not actual browser zoom. Full screen-reader/manual accessibility and independent scientific review remain unperformed.

Run from repository root with pinned validation requirements installed:

```sh
python -B scripts/safe_explorer.py --port 8039
# Separate shell with existing Playwright Core and Chrome:
CHROMIUM=/path/to/chrome node tests/evidence-review-browser.cjs
CHROMIUM=/path/to/chrome node tests/source-bound-browser.cjs
```
