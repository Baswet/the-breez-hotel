# Product decisions — Phase 1 — 2026-12-03

This records decisions made during the Phase 1 audit, and the ones still waiting on you. It deliberately does not reopen settled visual-design ground (`docs/final-design-recommendation.md`, `research/design-analysis.md`) — those choices are recent, deliberate, and already live.

## Decided now (low-risk, reversible, no new cost)

1. **Don't recreate `CUSTOMER_RESEARCH.md` / `COMPETITOR_AND_REFERENCE_RESEARCH.md` from scratch.** This project already has `docs/RESEARCH_NOTES.md`, `research/design-analysis.md`, `research/hero-redesign-research.md`, `research/visual-inspiration-library.md`, and `research/hotel-photography-catalogue.md`. Duplicating them would create two sources of truth. New research effort goes toward the one area nothing in the repo has touched yet: backend/admin operational needs (below).
2. **Add an FAQ page** in Phase 2 — the one structural page missing from the proposed information architecture, and the natural home for "ask reception" answers once the hotel confirms them, without re-litigating other page content.
3. **Keep the existing enquiry UX pattern as the model for any future backend**: an enquiry is received, never auto-confirmed; the backend's job (Phase 3+) is to let staff *see and act on* what's currently only sent via the guest's own WhatsApp/email client — not to change what the guest sees happen when they submit.
4. **Correct the three stale documentation files** (`README.md`, `docs/PROJECT_OVERVIEW.md`, `docs/DEPLOYMENT_GUIDE.md`) to match reality — the site is live, the frontend is built, stage tables are outdated. Pure accuracy fix, no design/business judgment involved.

## Backend architecture: two viable options (your decision — this is a recurring-cost / infrastructure choice)

The public site is static (GitHub Pages can't run server code), so the backend is necessarily a **separate** service the public forms and an admin dashboard both talk to. I haven't assumed hosting — here are two realistic, maintainable options for a small independent hotel, compared on the criteria the brief asks for.

### Option A — PHP + MySQL on ordinary shared hosting (cPanel-style)

- **Fits if:** you already have, or are willing to buy, standard shared hosting — common and cheap in Kenya (roughly $3–10/month), often with cPanel, phpMyAdmin, one-click backups, and no separate account to manage.
- **Pros:** no new SaaS subscription; hosting model Kenyan small businesses and local devs already understand; full control of data residence; straightforward security model (password_hash, prepared statements, PHP sessions) well documented and easy for a future local developer to maintain without touching this stack.
- **Cons:** more manual security hardening up front (no managed auth/row-level security); file-upload handling (room photos) needs explicit validation; you manage backups/renewal yourself (though cPanel usually automates this).

### Option B — Managed backend-as-a-service (e.g. Supabase: Postgres + Auth + Storage)

- **Fits if:** you'd rather not manage a server or database at all, and are comfortable with a third-party platform holding guest-enquiry data.
- **Pros:** built-in authentication and role-based access, automatic backups, generous free tier that almost certainly covers a single hotel's enquiry/reservation volume, fast to build a dashboard against (any frontend framework, or even the static-site pattern extended with JS).
- **Cons:** recurring platform dependency; guest data lives on a third-party's infrastructure (worth weighing against Kenyan data-protection expectations); free-tier limits would need watching if traffic grows a lot; less transferable to "any local host" if you ever want to move away from it.

### Recommendation

**Option A (PHP + MySQL on shared hosting)**, *if* you already have or plan to get ordinary shared hosting — it avoids a new recurring SaaS cost, keeps guest data under the hotel's own hosting account, and matches the brief's own preference ("may use PHP and MySQL if compatible with the actual hosting environment... avoid unnecessary infrastructure... a small hotel operation can manage"). Option B is the fallback if you'd rather not deal with a database/server at all and accept the trade-offs above.

**This is the one decision I'm not making for you**, because it's a recurring-cost and infrastructure choice, and because I don't yet know what hosting (if any) you already have for the domain this site might eventually move to. Everything else in Phase 1 proceeds regardless of which you pick — the database design and API shape in `docs/DATABASE_DESIGN.md` (Phase 3) will be written to work with either.

## Explicitly deferred to later phases (not decisions, just scope notes)

- Payments: no payment integration in any phase unless you separately request and approve it (per the brief itself).
- WhatsApp Business API: the current direct `wa.me` link approach stays unless/until you ask for an official integration.
- Branch cleanup (the large stack of `backup-*`/`rollback-*` branches): left untouched; worth a deliberate cleanup pass once the backend work is stable, with your explicit go-ahead before anything is deleted.
