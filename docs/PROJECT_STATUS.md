# Project status

Last updated: 2026-12-04. Working branch: `docs/phase1-audit-2026-12-03` (not yet merged to `main`, not pushed).

Statuses: NOT STARTED · IN PROGRESS · COMPLETED · BLOCKED · NEEDS OWNER CONFIRMATION

| # | Phase | Status | Notes |
|---|---|---|---|
| 1 | Project inspection | COMPLETED | `docs/PROJECT_AUDIT.md`. Live site, branches, build and deploy path verified. |
| 2 | Research | COMPLETED (existing) | Substantial research already in `research/` and `docs/RESEARCH_NOTES.md`; not duplicated. |
| 3 | Business facts | NEEDS OWNER CONFIRMATION | Confirmed vs. unconfirmed facts in `docs/HOTEL_INFORMATION_TO_CONFIRM.md` (rates, check-in/out, pool hours and charges, payment and cancellation terms). |
| 4 | Information architecture | COMPLETED | 10 public pages plus Questions (FAQ), linked from menu, footer, Contact and Book. |
| 5–12 | Design and page completion | COMPLETED | Existing `heroes-v2` design kept. Added the Questions page; no other page needed rebuilding. |
| 13 | Enquiry journeys | COMPLETED (frontend) | Booking, event and contact forms tested end to end with fictional data. Phone validation and message wording fixed. Enquiries go to WhatsApp or email; nothing is stored on a server yet. |
| 14 | Mobile and responsive | COMPLETED | `tools/check_pages.py`: all pages at 1920–360 px, no horizontal overflow. |
| 15 | SEO | COMPLETED | Titles, descriptions, canonical, Open Graph, sitemap, robots, Hotel and FAQPage structured data. |
| 16 | Accessibility, security, performance | IN PROGRESS | Tap targets fixed on Rooms; skip link, labels, reduced motion present. Full WCAG 2.2 AA audit still to do. |
| 17 | Integration QA | COMPLETED (frontend) | See above. |
| 18 | cPanel preparation | COMPLETED | Staging subdomain `breez.germaineinstitute.ac.ke` created in its own folder; `BREEZ_TARGET=cpanel` build. |
| 19 | cPanel deployment | IN PROGRESS | |
| 20 | Production verification | NOT STARTED | |
| 21 | Handover | NOT STARTED | |
| — | Backend (enquiry storage, admin) | BLOCKED | PHP + MySQL chosen. Needs a MySQL database and user created by the owner in cPanel (credentials are not entered by Claude). |
| — | Hotel's own domain | NEEDS OWNER CONFIRMATION | Staging runs under the Institute's domain, hidden from search, until the hotel's domain exists. |

## How to resume

1. Source photos are not in Git: copy them into `assets/images/breez/` before building.
2. Build: `python tools/build_site.py` (GitHub Pages) and `BREEZ_TARGET=cpanel python tools/build_site.py` (cPanel, output in `build/cpanel/`).
3. QA: serve `build/cpanel` on port 8765, then `python tools/check_pages.py *.html` from that folder (Playwright in `.venv`).
