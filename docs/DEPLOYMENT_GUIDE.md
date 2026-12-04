# Deployment guide

> **Status: live.** The frontend is deployed and current: `gh-pages` is built from `site/` (via `python3 tools/build_site.py`) and serves https://baswet.github.io/the-breez-hotel/. Confirmed up to date with `main`/`heroes-v2` as of the 2026-12-03 audit (`docs/PROJECT_AUDIT.md`). Deploys are manual (no CI workflow publishes `gh-pages` automatically yet). Nothing beyond this GitHub Pages preview will be published to the hotel's own domain or hosting without the hotel's explicit approval.

## Before any production-domain launch

- [ ] Hotel management approves all text, room details, rates and policies
- [ ] Written permission for every hotel photograph and video used
- [ ] The hotel's domain ownership and security are verified before the site is connected to it
- [ ] Contact numbers, WhatsApp and email confirmed
- [ ] Forms tested end to end (stage two back end)

## Preview hosting (current)

The frontend is static HTML, CSS and JavaScript, hosted as a preview on GitHub Pages:

1. Repository **Settings → Pages**, source: `gh-pages` branch.
2. Publish by building (`python3 tools/build_site.py`) and pushing the contents of `site/` to `gh-pages`.
3. This preview does not accept real bookings — forms hand off to the guest's own WhatsApp/email client, and reception confirms by reply.

## Production hosting (backend — planned, Phase 3)

Backend hosting decision (shared PHP/MySQL hosting vs. a managed backend-as-a-service) is tracked in `docs/PRODUCT_DECISIONS.md` and is not yet made. Steps will be documented here once that decision is confirmed and Phase 3 begins, including environment variables kept out of Git, backups and rollback.
