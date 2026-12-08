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

## Navigation refinement and Rooms clean-up (2026-12-04, deployed)

Branch `feature/rooms-content-dashboard-2026-12-04`. Tested on the local `build/cpanel/` (127.0.0.1:8765), then on the live site after the deploy.

**What changed**
- Every page uses one header. Pages that open on a photograph or a dark band (Home, Rooms, Pools, Dining, Meetings & Events, Gallery, About) are transparent with light type over the opening. Pages that open on ivory (Contact, Book, Questions, Credits, 404) are transparent with dark type. Once scrolled, every page turns ivory (`rgba(246,241,231,.97)`) with dark type.
- The header is slimmer: 84 px at the top and 64 px once scrolled (68 / 58 px on phones), with a smaller mark, tighter link spacing and a 40 px Book button.
- Rooms: the comparison table, meal packages, families and extra guests, and staying for an event are removed from the markup. Their CSS and JS, the "Compare with other rooms" buttons, the index links to them, and the Meals column in the room facts are gone too. Links that pointed at them now go to `rooms.html#good-to-know` (Home) and `rooms.html` (Events).

| Check | Local | Live |
|---|---|---|
| Navigation, 12 pages × 1440 / 1024 / 390 px: transparent at the top, fixed, height, ivory after scrolling, slimmer when solid, dark type with ≥ 4.5:1 contrast, transparent again at the top, every header and menu link 200, menu opens, Escape and Close shut it, Book visible (header button; the bottom dock on phones), no script errors | 780 / 783 | 780 / 783 |
| Rooms removal and new paths (removed sections and their text absent, four room showcases, photographs, booking prefill, floating action, events prefill, gallery, preview) | 87 / 87 | 87 / 87 |
| Customer journeys | 146 / 148 | 145 / 148 |
| Dashboard `/manage/` | 33 / 33 | 32 / 33 (the one failure is the Google Fonts request axe makes, blocked by the site's own Content Security Policy; without axe there are no errors, as recorded for the previous release) |
| Accessibility, axe WCAG 2.2 AA | 0 violations | 0 violations |
| Links and console sweep | 232 links, no problems | 232 links, no problems |
| Responsive layout, 13 pages × 8 widths | 104 / 104 ok | — |
| Server integrity (`verify_deploy.php`) | — | 239 / 239; `api/config.php` still 403 |

**Known failures, not caused by this change**
- **Meetings layout shift.** CLS is 0.54 on desktop and 0.21 on phones. It comes from the Meetings hero window animation (`me-hero-win`), and the live site measured the same values before this release.
- **Journeys.** The failures are the headless-only "Transition was aborted" message on `book.html`. One local image decode failed because the local server dropped a connection under load.

Visually checked on desktop and phone:
- header strips at the top and after scrolling on every page;
- on Rooms, the last room runs straight into "Good to know" with no gap.

## Development phase: rooms, pathways, dashboard (local build, 2026-12-04)

Branch `feature/rooms-content-dashboard-2026-12-04`, `build/cpanel/` served on 127.0.0.1:8765. Not yet deployed.

| Check | Result |
|---|---|
| Customer journeys (pages, images, CSP, menu, gallery, lightbox, room→booking prefill, WhatsApp hand-off, FAQ, map), 1440 and 390 px | 147 / 148. The one failure is the known headless-only "Transition was aborted" message on `book.html`, which real Chrome does not show |
| New behaviours (four dossiers, no proposed prices or times on the page, comparison toggles and minimum of one room, compare-add highlight, photographs button opens the viewer, Book this room prefills the form, floating action follows the room and hides over the comparison, Events occasion prefills the enquiry, `?event=` prefill, every occasion matches a form option, gallery `#rooms` filter, viewer links to a page, Dining anchors, Contact pathways, every in-page link on 8 pages resolves, preview hydration in this browser only), 1440 and 390 px | 67 / 67 |
| Dashboard `/manage/` (all 9 sections render, noindex, not linked from the site, edit and approve a rate, effective dates hide a future rate, overview Approve, gallery hide, four-photograph limit, publish copies the draft and keeps a restore point, `?preview=published` shows the rate while the normal site is unchanged, unpublish, restore, export downloads the content file, axe on 6 sections, phone width with no sideways scroll, no script errors) | 33 / 33 |
| Accessibility, axe WCAG 2.2 AA, 12 pages × 2 widths | 0 violations (fixed during the phase: package numerals, labels on the stone band, a definition list in the dashboard) |
| Links and console sweep | 236 internal links and anchors resolve; no script errors. One external request (Google Fonts) timed out once on this connection |
| Build-only features checked with temporary approved values, then restored byte for byte | Notice line renders; approved menu renders on Dining; a rate dated in the future stays "On request" |

Found and fixed during the phase:
- the Double Room strip repeated a photograph;
- the room index labels overlapped on phones;
- the floating action covered the comparison table;
- balconies were claimed although platforms disagree (now "Ask us");
- the "Ask" links were misaligned on the green band;
- tel and email links were underlined in the pathways list;
- the dashboard overflowed on phones;
- `gallery.html#rooms` and `#events` had no anchor without the script.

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

### Third deploy: live build (commit `47c7528`)

Changes: the site's own address in canonical/Open Graph/sitemap, design lab removed, Content Security Policy, `.htaccess` comment. Sending stays off (owner decision).

| Check | Local (CSP added by the test) | Live |
|---|---|---|
| Customer journeys at desktop 1440, tablet 820, phone 390: every page loads, no broken images, menu (phone/tablet) or desktop nav, gallery filter, lightbox open/next/close, room → booking prefilled, empty booking blocked, filled booking hands off to WhatsApp with the details, FAQ opens, map embed present | all pass | all pass (145 checks) |
| Content Security Policy violations, every page, three widths | none | none (real header) |
| Accessibility (axe, WCAG 2.2 AA rules) | 0 violations | 0 violations |
| Links and console | 192 ok | 192 ok |
| Responsive, 12 pages × 8 widths | 96/96 | same files (hash-verified) |
| Server integrity | n/a | `verify_deploy.php` 233/233; removed afterwards |
| `lab/`, `MANIFEST.sha256`, `api/config.php` | n/a | 404, 403, 403 |
| Headers | n/a | CSP, HSTS, nosniff, frame, referrer, permissions, `X-Robots-Tag` present; HTTP → HTTPS 301 |
| Endpoint | n/a | GET 405; POST 503 `not_configured` (sending off) |

Known message, not a fault: in headless Chromium only, after some scripted sequences, entering the booking page logs "Transition was aborted because of invalid state" (the browser skipped the page-entry animation). The same steps in a normal Chrome window log nothing, and no function is affected.

Not exercised live: the endpoint's server-side checks (honeypot, timing, field validation, rate limit) run only while sending is on. They will be exercised with the owner's TEST message.

## Failures found and fixed

| Found by | Problem | Fix |
|---|---|---|
| Form test | Phone field accepted letters | Pattern plus 9–15 digit check, in the browser and on the server |
| Form test | Contact message ended "confirm availability and rate" | Closing line depends on the form |
| Link check | Directions searched by name | Directions use the hotel's coordinates |
| Layout check | Rooms tabs and slide dots under 24 px (WCAG 2.5.8) | Enlarged |
| axe | Logo, footer logo and two menu tiles: visible text not part of the accessible name (2.5.3 Label in Name) | Names now contain the visible text ("The Breez Hotel · Busia, home"); a space separates the menu tile caption words |
| axe | Meetings slogan used `aria-label` on a paragraph | Removed; the words are read as written |
| Journey test | Design lab page published with the site | Left out of the cPanel build and deleted on the server |
| Review | Canonical and share links pointed at the GitHub Pages copy | cPanel build uses its own address |
| Review | No Content Security Policy | Added and tested |
| axe | Contrast: gold "Book" buttons on Rooms/Pools 2.6:1, light labels on teal 4.49:1, the header Book button on the Book page 2:1 | Dark text on the gold buttons (6.2:1, cream on hover), light label colour `#E8D8C3` (4.9:1), Book button keeps dark text when it is the current page (4.95:1) |

## Not covered by automated tests

- Screen reader walk-through (NVDA or VoiceOver) and keyboard-only pass by a person. axe finds roughly a third to a half of WCAG issues, so this is still recommended before the permanent launch.
- Real email delivery: needs the owner to confirm the inbox and allow one TEST message.
- Browsers other than Chromium (Safari on iPhone is the one most worth a manual look).

## Digital menu (/menu/), local build, 7 December 2026

Build `menu b99322744f` (110 files, 4.20 MB), served locally. Script: `tools/test_menu.py`. Every request outside the menu's host was blocked during the tests, so the page is proven not to need Google Fonts, a CDN or any outside service.

| Run | Result |
|---|---|
| Android profile (Pixel 7, Chromium) | all pass |
| iPhone 13 profile (WebKit, the Safari engine) | all pass |
| iPhone 13 size (Chromium) | all pass |
| Tablet (iPad Mini size) and desktop 1440 px | all pass |
| **Total, cPanel build** | **175/175** |
| Hotel Wi-Fi edition over the LAN address (http://192.168.1.102:8790/menu/) | 135/135 (offline-cache section not applicable on plain http) |

Covered: no sideways overflow; every photograph loads; tap targets ≥ 32 px; one tab per category, each scrolling to its section; all 74 dishes listed with the price from `content/menu.json`; no broken links; empty state; add, +/−, remove, clear; tray and badge totals; list and table number survive a reload; waiter view; WhatsApp text; dish sheet with quantity; search including synonyms and the no-result message; no console errors.

Offline: after the first visit the browser context was put offline (network cut for the page and its service worker, not throttled) and the menu reloaded: all dishes, all photographs, brand fonts, the "Offline" pill, the order list (with the "WhatsApp needs internet" warning) and dish links worked.

Update: changing a price and the version, rebuilding and reloading showed the new price at once, offered "A newer menu is ready", replaced the saved copy (old cache deleted) and the new price then showed offline too. `content/menu.json` was restored byte for byte afterwards.

Accessibility (axe-core 4.x, phone and desktop, including the open order list): 0 violations, after fixing aria-labels that did not contain the visible text.

Performance, first visit on a throttled 1.6 Mbps / 150 ms phone connection: first paint 1.3 s, largest paint 1.6 s, layout shift 0.065, 563 KB in 12 requests. The full offline copy (4.2 MB) downloads afterwards in the background.

QR: the public QR PNG and the QR on the rendered printable card decode (OpenCV) to `https://breez.germaineinstitute.ac.ke/menu/`.

### Live, after deployment (7 December 2026)

- `verify_deploy.php`: 350/350 files match the manifest (239 earlier site files and 111 menu files).
- `tools/test_menu.py https://breez.germaineinstitute.ac.ke/menu/`: **175/175**, including offline reloads in Chromium and WebKit with the network cut. The test's waits were lengthened for the shared host (photographs up to 20 s, service worker up to 25 s); no check was loosened.
- Headers: `index.html`, `sw.js` and the manifest `no-cache`; `Service-Worker-Allowed: /menu/`; correct types for webp, woff2 and the manifest; folder listing refused (403); the site CSP applies and nothing breaks it; noindex kept.
- The rest of the site: every page byte-identical to the build and 200; the enquiry API responds as before; `api/config.php` was not shipped, so email stays off.

**Not yet tested:** real phones scanning a printed card; the hotel Wi-Fi edition with the internet genuinely disconnected at the router (needs someone on site).

## About page margin artwork, 8 December 2026

Live after deployment (`verify_deploy.php` 350/350; every page byte-identical to the build).
At 1920, 1440, 1280, 1024, 768, 430, 390 and 360 px on https://breez.germaineinstitute.ac.ke/about.html:
no sideways overflow; no artwork over any link or button (element-at-point test on every link and button in the page
and footer); no artwork box overlapping any text; no content clipped by the sections' new `overflow:hidden`; no artwork
inside the hero; no console errors. The hero markup is byte-identical to the previous live page. The layered waves and
artwork appear only on About; the other pages keep the shared footer edge. Links on the page are unchanged.
