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

## cPanel staging: breez.germaineinstitute.ac.ke

A **temporary staging** address on the owner's cPanel account, in its own folder. It is not the hotel's approved public domain, and it is kept out of search results (`X-Robots-Tag`, meta `noindex`, `robots.txt`). It shares the account with the Germaine Institute sites; nothing here touches their folders, apps or settings.

| Item | Value |
|---|---|
| Document root | `~/breez.germaineinstitute.ac.ke` (its own folder; created 2026-12-04, not shared with any other domain) |
| Outside the web root | `~/breez-data/` (rate-limit counters, outcome log; later the database settings) |
| HTTPS | Valid certificate on the subdomain; `.htaccess` redirects HTTP to HTTPS |
| PHP | Account default (version reported by `verify_deploy.php`) |

### Deploying

1. Copy the source photos into `assets/images/breez/` (they are not in Git).
2. `BREEZ_TARGET=cpanel python tools/build_site.py`, then QA (`docs/TESTING_REPORT.md`).
3. `python tools/package_cpanel.py`. It writes `build/breez-part1..N.zip` (each under 10 MB), `MANIFEST.sha256` and `PARTS.sha256`, and stops if any file is missing, duplicated or altered.
4. **Back up first**: in cPanel File Manager, compress the document root to `~/breez-backups/site-YYYYMMDD-HHMM.zip` (outside the web root).
5. Upload the parts to the document root (File Manager → Upload) and extract them in order 1, 2, 3. Parts never share a file, so order does not change the result. Delete the zips afterwards.
6. `.htaccess`: the server's file contains a block cPanel manages (`# BEGIN cPanel-generated php ini directives` … `# END …`). Keep that block and replace everything else with `build/cpanel/.htaccess`.
7. Upload `tools/verify_deploy.php` to the document root, open `https://breez.germaineinstitute.ac.ke/verify_deploy.php`, confirm `"ok": true` with every file matching, then **delete it**.
8. Check every page over HTTPS on desktop and phone (see `docs/TESTING_REPORT.md`).

### Rolling back

Delete the site files from the document root (keep `.well-known`, `cgi-bin`, `.user.ini`, `php.ini`), extract the most recent zip from `~/breez-backups/`, and restore the `.htaccess` from that backup.

### Switching on email delivery

`api/config.php` holds `'enabled' => false`. After the owner confirms the inbox (`thebreezhotel@gmail.com`, the address published on the site), set it to `true` in File Manager, or rebuild with `BREEZ_MAIL_ENABLED=1`. Then send one test enquiry marked TEST and confirm it arrives (check the spam folder the first time).

## Production hosting (backend — planned, Phase 3)

Backend hosting decision (shared PHP/MySQL hosting vs. a managed backend-as-a-service) is tracked in `docs/PRODUCT_DECISIONS.md` and is not yet made. Steps will be documented here once that decision is confirmed and Phase 3 begins, including environment variables kept out of Git, backups and rollback.
