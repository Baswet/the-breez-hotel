# Project status

Last updated: 2026-12-04. Working branch: `docs/phase1-audit-2026-12-03`, pushed to GitHub. `main` and `gh-pages` unchanged (not needed for the cPanel site).

**Live website: https://breez.germaineinstitute.ac.ke** (temporary domain, hidden from search until the hotel's permanent domain is confirmed).

Statuses: NOT STARTED · IN PROGRESS · COMPLETED · BLOCKED · NEEDS OWNER CONFIRMATION

| # | Phase | Status | Notes |
|---|---|---|---|
| 1 | Project inspection | COMPLETED | `docs/PROJECT_AUDIT.md`. Live site, branches, build and deploy path verified. |
| 2 | Research | COMPLETED (existing) | Substantial research already in `research/` and `docs/RESEARCH_NOTES.md`; not duplicated. |
| 3 | Business facts | NEEDS OWNER CONFIRMATION | Confirmed vs. unconfirmed facts in `docs/HOTEL_INFORMATION_TO_CONFIRM.md` (rates, check-in/out, pool hours and charges, payment and cancellation terms). The site says "ask reception" wherever a fact is unconfirmed. |
| 4 | Information architecture | COMPLETED | 10 public pages plus Questions (FAQ), linked from menu, footer, Contact and Book. |
| 5–12 | Design and page completion | COMPLETED | Existing `heroes-v2` design kept. Added the Questions page; no other page needed rebuilding. |
| 13 | Enquiry journeys | COMPLETED | Booking, event and contact forms tested with fictional data. WhatsApp and the guest's mail app work now. Server email delivery (`src/api/enquiry.php`, no database) is built and deployed but **switched off** until the owner confirms the inbox. |
| 14 | Mobile and responsive | COMPLETED | 96/96 page-width checks, locally and on staging. |
| 15 | SEO | COMPLETED | Titles, descriptions, canonical, Open Graph, sitemap, robots, Hotel and FAQPage structured data. Staging is noindex. |
| 16 | Accessibility, security, performance | COMPLETED (automated) | axe WCAG 2.2 AA: 0 violations on 12 pages × 2 widths after fixing label-in-name, ARIA and contrast issues. Security headers, endpoint controls: `docs/SECURITY_AND_PRIVACY.md`. A manual screen-reader pass is still recommended before the permanent launch. |
| 17 | Integration QA | COMPLETED | `docs/TESTING_REPORT.md`. |
| 18 | cPanel preparation | COMPLETED | Staging subdomain `breez.germaineinstitute.ac.ke` in its own folder; `BREEZ_TARGET=cpanel` build; verified packaging (`tools/package_cpanel.py`). |
| 19 | cPanel deployment | COMPLETED | Live build (commit `47c7528`) deployed 2026-12-04; server files verified 233/233 against the build. Backups in `~/breez-backups/`. |
| 20 | Production verification | COMPLETED (temporary domain) | HTTPS, redirects, headers, 404, blocked config, endpoint responses, live form fallback, layout and links: `docs/TESTING_REPORT.md`. Production (hotel domain) not started: no domain yet. |
| 21 | Handover | IN PROGRESS | Docs current: DEPLOYMENT_GUIDE, SECURITY_AND_PRIVACY, DATABASE_DESIGN, TESTING_REPORT. Waiting on the owner items below. |
| — | Staff tools (enquiry inbox, reservations, admin) | NOT STARTED, needs owner | Needs a MySQL database and user created by the owner (`docs/DATABASE_DESIGN.md`). Not needed for the public site. |
| — | Hotel's own domain | NEEDS OWNER CONFIRMATION | Staging stays on the Institute's subdomain, hidden from search, until the hotel's domain is confirmed. |

## Development phase: research, rooms, pathways, dashboard (2026-12-04)

Branch `feature/rooms-content-dashboard-2026-12-04`. Not yet deployed: the live site is still the 47c7528 build until the owner approves deployment.

| Area | Status | Where |
|---|---|---|
| Market research, competitor prices (13 hotels, KES), recommendations, owner checklist | COMPLETED | `docs/HOTEL_MARKET_RESEARCH.md`, `COMPETITOR_PRICE_COMPARISON.md`, `HOTEL_INFORMATION_RECOMMENDATIONS.md`, `HOTEL_INFORMATION_TO_CONFIRM.md` |
| One content source (`content/site.json`) with statuses; proposals never shown publicly | COMPLETED | `docs/CONTENT_MANAGEMENT.md` |
| Rooms page: index, a dossier per room (price, facts, photographs, book, ask), good to know, floating booking action. The comparison, meal packages, families and event-stay sections were removed on 2026-12-04 at the owner's request | COMPLETED | `rooms.html` |
| Pathways: Home "Plan your visit"; Dining index and hours; Pools facts; Events "What are you planning?" with prefilled enquiry; Gallery photos link to pages; Contact "How can we help?"; FAQ from content | COMPLETED | all pages |
| Supplementary photography | COMPLETED (none needed) | `docs/IMAGE_SOURCE_REGISTER.md`. The expansion uses only the hotel's own photographs; the register lists the 12 credited stock photos already in use |
| Content dashboard `/manage/` (passwordless demonstration, browser-only drafts, preview, publish, restore, export) | COMPLETED (demonstration) | `docs/CONTENT_MANAGEMENT.md`. The production publish endpoint needs the owner's decision |
| Testing | COMPLETED | `docs/TESTING_REPORT.md` |
| Live deployment | COMPLETED | Deployed 2026-12-04 (commit `47c4733`), backup `site-20261204-v3-before-rooms.zip` |
| Navigation: one header on every page (transparent over the opening, ivory with dark type once scrolled, slimmer) | COMPLETED, deployed | `tools/build_site.py` (`HDR_OVER`), `src/css/heroes.css`, `src/css/site.css`, `src/js/site.js`; backup `site-20261204-v4-before-nav.zip` |
| Digital restaurant menu at `/menu/` (photographs, search, order list kept on the phone, offline, QR cards, hotel Wi-Fi edition) | COMPLETED, deployed 2026-12-07 with prices marked proposed | `content/menu.json`, `src/menu/`, `tools/build_menu.py`, `tools/menu_qr.py`, `tools/menu_local_server.py`, `tools/test_menu.py`; `docs/MENU_RESEARCH.md`, `docs/MENU_GUIDE.md`; backup `site-20261207-v5-before-menu.zip` |
| About page: artistic side-margin artwork below the hero, through to a layered four-wave footer transition (About only) | COMPLETED, deployed 2026-12-08 | `tools/about_art.py`, `tools/build_site.py` (`about()`), `src/css/heroes.css` (end, scoped to `.p-about`); backup `site-20261208-v6-before-about-margins.zip` |

## Waiting on the owner

1. Confirm that `thebreezhotel@gmail.com` is the inbox for website enquiries and allow one TEST message; then set `'enabled' => true` in `api/config.php` on the server. (2026-12-04: owner chose to keep sending off for now.)
2. The hotel's permanent domain.
3. Hotel facts in `docs/HOTEL_INFORMATION_TO_CONFIRM.md`.
4. Whether to merge the branch into `main` and refresh the GitHub Pages copy (not needed for the live site).
5. Optional: Directory Privacy password on the staging folder if it must be private (noindex hides it from search but does not lock it).
6. Only for the staff tools: create the database and user in `docs/DATABASE_DESIGN.md`.
7. Menu: approve or change the 74 recommended prices and confirm dishes and portions (`docs/MENU_RESEARCH.md` section 3); then set `price_status` to `approved` and redeploy `menu/`.
8. Menu: print and test the QR cards on real phones; decide whether to run the hotel Wi-Fi edition on an always-on hotel computer (`docs/MENU_GUIDE.md`), and test it on site with the internet unplugged at the router.

## How to resume

1. Source photos are not in Git: copy them into `assets/images/breez/` before building.
2. Build with the system Python (it has numpy and Pillow): `python tools/build_site.py` (GitHub Pages) and `BREEZ_TARGET=cpanel python tools/build_site.py` (cPanel, output in `build/cpanel/`).
3. QA: serve `build/cpanel` on port 8765, then `python tools/check_pages.py *.html` from that folder (Playwright in `.venv`); see `docs/TESTING_REPORT.md`.
4. Deploy: `docs/DEPLOYMENT_GUIDE.md` (full or `--update`).
