# Testing report

Date: 2026-12-04. Build: branch `docs/phase1-audit-2026-12-03`. Targets: `build/cpanel/` (served locally on port 8765) and the staging site https://breez.germaineinstitute.ac.ke/.

All form tests used fictional details. No email was sent to the hotel's inbox: sending is switched off on the server (`'enabled' => false`).

## How to repeat

| Check | Command | What passes |
|---|---|---|
| Responsive layout | serve `build/cpanel` on :8765, then from that folder `python ../../tools/check_pages.py *.html` | every page at 1920, 1440, 1024, 768, 430, 390, 375 and 360 px reports `ok` (no horizontal overflow) |
| Accessibility | axe-core 4.x through `axe-playwright-python`, rule tags wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa, at 1440 and 390 px with reduced motion | no violations |
| Links and console | load every page at 1440 and 390 px; record JS errors, console errors and failed same-origin requests; request every internal link and `#anchor` | none |
| Server integrity | upload `tools/verify_deploy.php`, open it, delete it | `"ok": true`, every manifest file matching |

## Results

### Local build

| Check | Result |
|---|---|
| Responsive layout | 96 of 96 ok (12 pages × 8 widths), before and after the accessibility fixes |
| Accessibility (axe) | First run: 3 rules failed (below). After fixes: **no violations** on all 12 pages at both widths |
| Links and console | 192 internal links and anchors ok; no JS errors, console errors or failed loads |
| Forms | Booking form prefilled from `?room=`; empty submit blocked with messages; phone rejects letters and fewer than 9 digits; WhatsApp message text correct per form; honeypot field never included in the message |

### Live staging (https://breez.germaineinstitute.ac.ke/)

| Check | Result |
|---|---|
| Server integrity | `verify_deploy.php`: 234 of 234 files matching, none missing or different; PHP 7.4.33. Script and upload zips deleted afterwards (to cPanel trash) |
| All 12 pages | 200 over HTTPS; unknown page returns the site's own 404 page with status 404 |
| HTTP | `http://` redirects 301 to `https://` |
| Headers | `X-Robots-Tag: noindex, nofollow`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `Strict-Transport-Security` present |
| Search | `robots.txt` is `Disallow: /`; every page has `<meta name="robots" content="noindex, nofollow">` |
| Protected files | `api/config.php` and `api/` return 403 |
| Endpoint | GET 405; same-origin POST 503 `not_configured` (sending off, as intended); cross-origin POST 403 `origin` |
| Live form | Contact form, email option, phone width 390 px: endpoint answered 503 and the page fell back to the guest's mail app ("Your email is ready to send"), without claiming anything was sent |
| Responsive layout | 96 of 96 ok over the real network |
| Links and console | 192 internal links and anchors ok; no JS errors, console errors or failed loads |
| Neighbouring sites | Domain list unchanged apart from the new subdomain (9 originals, each in its own folder). The Germaine sites answered as normal: germaineinstitute.ac.ke, ngazi, campushub, sheenah and election 200; germaineinstitute.com 301; portal.germaineinstitute.com 302; the api. and test. roots 404 (no page at their root; nothing of theirs was opened or changed) |

### Second deploy: accessibility update (same day)

| Check | Result |
|---|---|
| Before upload | Local: responsive 96/96, axe 0 violations, sweep clean |
| Package | `breez-update.zip`, 14 changed files plus manifest, 173,351 bytes; size on server identical. `api/config.php` deliberately not included |
| Backup first | `~/breez-backups/site-20261204-v1-deployed.zip` (17 MB) |
| Server integrity | `verify_deploy.php`: 234 of 234 matching; script and zip removed afterwards |
| Live accessibility (axe) | 0 violations, 12 pages at 1440 and 390 px |
| Live links and console | 192 internal links ok; no errors |
| Endpoint | still 503 `not_configured` (server configuration kept) |

## Failures found and fixed

| Found by | Problem | Fix |
|---|---|---|
| Form test | Phone field accepted letters | Pattern plus 9–15 digit check, in the browser and on the server |
| Form test | Contact message ended "confirm availability and rate" | Closing line depends on the form |
| Link check | Directions searched by name | Directions use the hotel's coordinates |
| Layout check | Rooms tabs and slide dots under 24 px (WCAG 2.5.8) | Enlarged |
| axe | Logo, footer logo and two menu tiles: visible text not part of the accessible name (2.5.3 Label in Name) | Names now contain the visible text ("The Breez Hotel · Busia, home"); a space separates the menu tile caption words |
| axe | Meetings slogan used `aria-label` on a paragraph | Removed; the words are read as written |
| axe | Contrast: gold "Book" buttons on Rooms/Pools 2.6:1, light labels on teal 4.49:1, the header Book button on the Book page 2:1 | Dark text on the gold buttons (6.2:1, cream on hover), light label colour `#E8D8C3` (4.9:1), Book button keeps dark text when it is the current page (4.95:1) |

## Not covered by automated tests

- Screen reader walk-through (NVDA or VoiceOver) and keyboard-only pass by a person. axe finds roughly a third to a half of WCAG issues, so this is still recommended before the permanent launch.
- Real email delivery: needs the owner to confirm the inbox and allow one TEST message.
- Browsers other than Chromium (Safari on iPhone is the one most worth a manual look).
