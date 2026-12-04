# Implementation roadmap — 2026-12-03

Phases follow the brief's own structure. Each phase ends with a report (inspected / researched / implemented / tested / what remains) before the next begins. Nothing here is destructive; branch `docs/phase1-audit-2026-12-03` holds Phase 1's output only.

## Phase 1 — Audit and research — ✅ done (this pass)

- Repository, branch, and deployment audit (`docs/PROJECT_AUDIT.md`)
- Hotel-fact confirmation checklist (`docs/HOTEL_INFORMATION_TO_CONFIRM.md`)
- Decisions made + backend architecture options (`docs/PRODUCT_DECISIONS.md`)
- Stale docs corrected (README, PROJECT_OVERVIEW, DEPLOYMENT_GUIDE)
- No destructive changes made; no branches deleted; no pushes without your sign-off

**Open item blocking Phase 3 start:** which backend hosting option (Option A or B in `docs/PRODUCT_DECISIONS.md`).

## Phase 2 — Public website completion (small, scoped)

Given the audit found the frontend already live and largely complete, Phase 2 here is narrow, not a rebuild:

1. Build the **FAQ page** (the one missing page) — structure only at first, populated as the hotel confirms policies (`docs/HOTEL_INFORMATION_TO_CONFIRM.md`).
2. Settle the two naming loose ends (Breez/Breeze spelling; "Double Room" vs "Standard Double") — one-line copy fixes once you confirm.
3. Run a full WCAG 2.2 AA pass page-by-page (not yet exhaustively done — see audit §5) and fix anything real that turns up.
4. No layout/visual rework planned — the current direction is recent and intentional.

## Phase 3 — Backend foundation (blocked on your hosting decision)

- Stand up the chosen stack (Option A or B), with migrations, not hand-written schema.
- Authentication + role-based access (Administrator / Reservation staff / Content manager, per the brief).
- A minimal secure API: create/read enquiries, update status, basic room CRUD.
- `docs/DATABASE_DESIGN.md` written against whichever option you pick.

## Phase 4 — Hotel operations

- Enquiry management (list, search, filter, status workflow, notes) — this is the single highest-value module, since it's the one real functional gap the audit found.
- Room management (edit descriptions/photos/facilities; never touches the "On request" rate unless you've supplied a verified one).
- Reservation records (not live availability — inventory/booking rules aren't defined yet, so no fake availability calculator).
- Gallery and FAQ content management.

## Phase 5 — Notifications and integration

- Wire the existing public forms to the new backend (today they go straight to WhatsApp/email; the backend adds a *parallel* record, it doesn't change what the guest sees).
- Email notifications only where an actual mail service is configured — logged, not assumed.

## Phase 6 — Security and performance

- OWASP-aligned pass on the new backend specifically (the current static frontend has no server-side attack surface to harden).
- Full accessibility + performance verification across both frontend and the new dashboard.

## Phase 7 — Complete testing

- All ten customer/staff journeys from the brief, run end to end with fictional test data, documented in `docs/TESTING_REPORT.md`.

## Phase 8 — Deployment

- Public site: unchanged deploy path (publish `site/` to `gh-pages`), now with FAQ added.
- Backend: deploy to the chosen host, verified live, commit recorded in `docs/DEPLOYMENT_GUIDE.md`.

## Decisions that need you before the next phase can start

1. **Backend hosting** (`docs/PRODUCT_DECISIONS.md`) — blocks all of Phase 3 onward.
2. **Hotel-confirmed facts** (`docs/HOTEL_INFORMATION_TO_CONFIRM.md`) — blocks FAQ content and any rate display, doesn't block the backend build itself.
3. **Push/PR for this Phase 1 branch** — docs only, no code changed, but I haven't pushed anything without asking first.
