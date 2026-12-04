# Project audit — 2026-12-03

This audit reflects the repository as it actually is on the `heroes-v2` branch (identical to `main` at the time of writing, commit `9f953d7`), which is what is deployed to `gh-pages` and live at https://baswet.github.io/the-breez-hotel/. It was produced by inspecting the repo, reading git history, reading `tools/build_site.py` (the single source of truth for every generated page), and loading the live site in a browser at desktop and mobile widths.

## 1. Repository and branch state

- **Owner:** Baswet (confirmed via local git identity `user.name=Baswet`, `user.email=manumanuver2@gmail.com`).
- **Active branch:** `heroes-v2`, currently identical to `main` (0 commits apart).
- **`origin/production`** is **60 commits behind** `heroes-v2` and dates from 2026-11-26 — it reflects an earlier design era (the three-concept "final design recommendation" stage, before the Casa Angelina/Bergen Harbour/Passalacqua-driven redesign). It is effectively abandoned but still exists; nothing was deleted.
- **A very large number of `backup-*` and `rollback-*` branches** exist, locally and on `origin` (40+ combined), one per risky edit made by earlier sessions. These are a deliberate safety net from prior work, not clutter to remove unilaterally — flagged in `docs/PRODUCT_DECISIONS.md` as a cleanup candidate requiring your sign-off.
- **`gh-pages`** (the branch GitHub Pages actually serves) is at commit `15c215a`, dated 2026-11-29 18:18 — the same commit as current `main`/`heroes-v2`. **The live site is up to date with the latest work**; nothing is stuck mid-deploy.
- **`.claude/`** (reference screenshots and research pins from prior Claude Code sessions) and **`tools/offline/`** are untracked. Left alone.

## 2. How the site is actually built and deployed

- Source of truth is **`tools/build_site.py`** — a single ~109 KB Python script containing all page copy, room/rate data, contact details, image manifests and HTML generation logic (not a templating framework; everything is in one generator).
- `python3 tools/build_site.py` writes the complete static site into `site/` (11 HTML pages + assets, sitemap, robots.txt, favicon, `.nojekyll`).
- `tools/check_pages.py` does responsive/overflow/tap-target QA at six widths (1920/1440/1024/768/390/360 px).
- Deployment = publishing `site/` to the `gh-pages` branch. There is **no CI workflow doing this automatically** (no `.github/workflows` found) — deploys are manual.
- **This is a 100% static site.** No server-side code, no database, nothing listening for form submissions. This matches README's own stage table (frontend done, backend "planned") but contradicts `docs/DEPLOYMENT_GUIDE.md`, which is stale (see §6).

## 3. Pages that exist today

Generated into `site/`: `index`, `about`, `book`, `contact`, `credits`, `dining`, `gallery`, `meetings`, `pools`, `rooms`, `404`.

Verified live (loaded in-browser, desktop + mobile 375×812, no console errors):

- **Home** — full-bleed cover photo, letter-reveal headline "The art of making you feel at home," Book/Explore CTAs, and (on mobile) a fixed bottom dock: Call · WhatsApp · Book. This already matches the Casa Angelina-style cinematic/editorial direction and the mobile-dock pattern described in `docs/final-design-recommendation.md`. Working well.
- **Navigation** (hamburger menu, verified via DOM read): Home, Rooms, Pools, Dining, **Meetings & Events**, Gallery, About, Contact, Book a stay — 9 destinations. Note: Events is **folded into "Meetings & Events"** rather than a separate page; this was a deliberate earlier design decision, not an oversight.
- Rooms, Pools, Dining, Meetings, Gallery, About, Contact, Book, Credits, 404 exist in `site/` but were not all re-verified pixel-by-pixel in this pass (time-boxed to Phase 1); their content was instead cross-checked against the generator source (§4) where it matters (room data, contact details, enquiry-form behaviour).

**Gap vs. the proposed information architecture: there is no FAQ page.** No file, no nav entry, no FAQ content anywhere in `tools/build_site.py` or `site/`. This is the one structural page missing from the brief's proposed IA.

## 4. Verified hotel facts (hard-coded consistently in `tools/build_site.py`)

| Fact | Value | Where used |
|---|---|---|
| Phone / WhatsApp | `0707 461 665` / `wa.me/254707461665` | header quick actions, mobile dock, footer, every enquiry form |
| Email | `thebreezhotel@gmail.com` | mailto fallback on every form |
| Location | `0.4564723, 34.1215845`, Kisumu–Busia Road, Busia | Google Maps embed + place link, footer coordinate stamp |
| Room categories | Standard Single, **Double Room**, Deluxe Room, King Room | `ROOMS` dict, rooms page, comparison table |
| Room rate | **"On request"** for every room, until a verified price is entered | explicit code comment: *"until a verified price is entered there it reads 'On request'"* |
| Breakfast | "Included as listed" per room | same dict |
| Booking/enquiry model | Forms **never claim a confirmed booking.** They build a WhatsApp message with a reference number ("Press send there") plus a `mailto:` fallback, and the confirmation copy explicitly says *"Nothing is booked yet. Reception confirms availability and rate by reply."* | `book.html`, contact/meetings enquiry forms |

This already satisfies the brief's core "accuracy first / no fake confirmations" requirement — it was clearly a deliberate, carefully-worded decision by earlier work, not an accident. **Preserve this pattern; do not let a future backend silently "auto-confirm" anything.**

One naming note, not a defect: the room called `Double Room` in code is what the brief calls "Standard Double." Harmless, but worth a single consistent name before any backend/database introduces a second source of truth for room category names.

## 5. What's missing relative to the brief (and relative to README's own roadmap)

Everything here is **new ground**, not a redo of existing work:

- **No backend of any kind.** No database, no API, no admin dashboard, no auth, no server code anywhere in the repo. `docs/PROJECT_OVERVIEW.md`'s own stage table already marks this as Stage 4, "Planned."
- **No FAQ page/content** (§3).
- **No enquiry persistence.** A submitted form only hands off to the guest's own WhatsApp/email client — the hotel has no record on the website side of who enquired, so there is nothing yet for staff to search, filter or mark "Confirmed." This is the single biggest functional gap the brief asks to close.
- **No automated deploy** (manual `gh-pages` publish only) and **no automated accessibility/performance testing** beyond the existing `check_pages.py` layout QA — no axe/Lighthouse CI run was found.
- **Full WCAG 2.2 AA audit not yet done.** Spot checks look promising (alt text on every image call, `aria-live` on form status, `aria-hidden`/`role="tab"` used correctly in the meetings carousel), but this hasn't been exhaustively verified page-by-page and should be a named task, not assumed.

## 6. Documentation inconsistencies found (fix without needing your input — pure accuracy corrections)

- **`docs/DEPLOYMENT_GUIDE.md` is stale and factually wrong.** It opens with *"Not deployed. No live site exists yet"* — false; the site has been live on `gh-pages` since before 2026-11-26 and is current as of 2026-11-29.
- **`README.md`** still describes the repo in stage-one terms ("Planned for the first (frontend) stage...", "`site/` ... will be added in the build stage") and lists an outdated top-level tree that omits `backups/`, `concepts/`, `design-review/`, `design-laboratory/`, `design-references/`, `research/`, and `site/` itself, all of which now exist.
- **`docs/PROJECT_OVERVIEW.md`**'s stage table marks "Design: In progress" and "Frontend: Planned" — both are done and live.

These will be corrected as part of closing out Phase 1 documentation (no design or business decision involved — just making the docs match reality).

## 7. What must be preserved

- The whole visual/editorial direction on `heroes-v2` (Casa Angelina / Bergen Harbour / Passalacqua-influenced redesign) — it is recent, deliberate, already matches the brief's own design references, and is the version that is actually live.
- The "accuracy first, no invented content, no fake confirmations" discipline baked into `tools/build_site.py`.
- The mobile bottom dock (Call/WhatsApp/Book), the WhatsApp-with-prepared-message + email-fallback enquiry pattern, and the "On request" rate convention.
- The large backup/rollback branch history (do not delete without your explicit sign-off).

## 8. What this audit deliberately does not re-do

This project already has a substantial, credible research trail from earlier work:

- `docs/RESEARCH_NOTES.md` — hotel-fact research method and confirmation checklist (full dossier deliberately kept out of the public repo).
- `research/design-analysis.md`, `research/hero-redesign-research.md`, `research/visual-inspiration-library.md`, `research/hotel-photography-catalogue.md`, `research/design-experiments/` (26 standalone experiments), `docs/identity-studies/`.
- `docs/photo-curation-2026-11-26.md`, `docs/visual-design-system.md`, `docs/visual-assets-register.md`, `docs/ASSETS_AND_LICENSING.md`, `docs/enhancement-review.md`.

Rather than write new `CUSTOMER_RESEARCH.md` / `COMPETITOR_AND_REFERENCE_RESEARCH.md` files that would duplicate this, `docs/PRODUCT_DECISIONS.md` references them directly and focuses new research on the genuinely unaddressed area: **backend/admin operational needs**, which nothing in the repo has looked at yet.
