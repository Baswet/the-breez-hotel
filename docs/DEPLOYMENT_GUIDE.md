# Deployment guide

> **Status: live.** The frontend is deployed and current: `gh-pages` is built from `site/` (via `python3 tools/build_site.py`) and serves https://baswet.github.io/the-breez-hotel/. Confirmed up to date with `main`/`heroes-v2` as of the 2026-12-03 audit (`docs/PROJECT_AUDIT.md`). Deploys are manual (no CI workflow publishes `gh-pages` automatically yet). Since 2026-12-04 the newer branch build also runs on a hidden staging address on cPanel (below); `gh-pages` has not been updated with this branch's work. Nothing will be published to the hotel's own domain without the hotel's explicit approval.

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

## Live website (cPanel): https://breez.germaineinstitute.ac.ke

The working website, on the owner's cPanel account in its own folder, until the hotel's permanent domain is confirmed (owner decision, 2026-12-04). The cPanel build uses this address for canonical links, Open Graph and the sitemap (`BREEZ_HOST` changes it), leaves out the design lab, and is kept out of search results (`X-Robots-Tag`, meta `noindex`, `robots.txt`) until the permanent domain exists. It shares the account with the Germaine Institute sites; nothing here touches their folders, apps or settings.

| Item | Value |
|---|---|
| Document root | `~/breez.germaineinstitute.ac.ke` (its own folder; created 2026-12-04, not shared with any other domain) |
| Outside the web root | `~/breez-data/` (rate-limit counters, outcome log; later the database settings) |
| HTTPS | Valid certificate on the subdomain; `.htaccess` redirects HTTP to HTTPS |
| PHP | 7.4.33 (account default, reported by `verify_deploy.php`); `enquiry.php` uses nothing newer |
| Backups | `~/breez-backups/`: `site-20261204-before-first-deploy.zip` (empty folder as created), `site-20261204-v1-deployed.zip` (first deploy), `site-20261204-v2-before-live.zip` (before the live build), `site-20261204-v3-before-rooms.zip` (before the rooms and dashboard release), `site-20261204-v4-before-nav.zip` (before the navigation and Rooms clean-up release), `site-20261207-v5-before-menu.zip` (before the digital menu), `site-20261208-v6-before-about-margins.zip` (before the About margin artwork) |
| Source | GitHub `Baswet/the-breez-hotel`, branch `feature/rooms-content-dashboard-2026-12-04` (current live build; earlier: `docs/phase1-audit-2026-12-03`). `main` and `gh-pages` are unchanged: cPanel is deployed from the build, so neither is needed for it |

### Deploy record

| Date | What | Verified |
|---|---|---|
| 2026-12-04 | First deploy: 3 parts, 234 files, `.htaccess` merged with the cPanel block | `verify_deploy.php` 234/234; live checks in `docs/TESTING_REPORT.md` |
| 2026-12-04 | Accessibility update: `breez-update.zip`, 14 files | `verify_deploy.php` 234/234; live axe 0 violations (`docs/TESTING_REPORT.md`) |
| 2026-12-04 | **Live build**, commit `47c7528`: own canonical address, design lab removed (`lab/` deleted on the server), Content Security Policy, `.htaccess` replaced (cPanel block kept). Backup first: `site-20261204-v2-before-live.zip` | `verify_deploy.php` 233/233; live journeys, CSP, axe and links (`docs/TESTING_REPORT.md`) |
| 2026-12-04 | **Rooms, pathways and dashboard**, commit `47c4733`: `--update` package, `manage/` added. Backup first: `site-20261204-v3-before-rooms.zip` | `verify_deploy.php` 239/239; live paths, dashboard, journeys and axe (`docs/TESTING_REPORT.md`) |
| 2026-12-04 | **Navigation and Rooms clean-up**: one header for every page (transparent at the top, ivory once scrolled, slimmer); comparison, packages, families and event-stay sections removed from Rooms. `--update` package, 15 files, no deletions, `api/config.php` not included. Backup first: `site-20261204-v4-before-nav.zip` | `verify_deploy.php` 239/239; live checks in `docs/TESTING_REPORT.md` |
| 2026-12-07 | **Digital menu at `/menu/`**: a separate static page with its own fonts, styles, script, photographs and offline service worker; prices shown as proposed. `--update` package, 111 new files all under `menu/`, no other file changed or deleted, `api/config.php` not included. Backup first: `site-20261207-v5-before-menu.zip` | `verify_deploy.php` 350/350; `tools/test_menu.py` live 175/175 (offline included); every existing page byte-identical to the build |
| 2026-12-08 | **About page margin artwork**: decorative side-margin art from Our Story to the footer (fern, rail with diamonds, S-curve, palm frond, pavilion arch, corner lines, section labels) and four layered waves into the footer, About only; hero unchanged. `--update` package, 14 files (`about.html`, `assets/heroes.css`; 11 pages only for the stylesheet version; `sitemap.xml` dates), no deletions, `api/config.php` not included. Backup first: `site-20261208-v6-before-about-margins.zip` | `verify_deploy.php` 350/350; every page byte-identical to the build; About checks live at 8 widths |

### Deploying

Note: `tools/build_site.py` empties `build/cpanel/` before building, which removes the menu build. After every site build, run `python tools/build_menu.py` (the venv Python) before packaging, or the package will list `menu/` files to delete.

1. Copy the source photos into `assets/images/breez/` (they are not in Git).
2. `BREEZ_TARGET=cpanel python tools/build_site.py`, then QA (`docs/TESTING_REPORT.md`).
3. `python tools/package_cpanel.py`. It writes `build/breez-part1..N.zip` (each under 10 MB), `MANIFEST.sha256` and `PARTS.sha256`, and stops if any file is missing, duplicated or altered.
4. **Back up first**: in cPanel File Manager, compress the document root to `~/breez-backups/site-YYYYMMDD-HHMM.zip` (outside the web root).
5. Upload the parts to the document root (File Manager → Upload) and extract them in order 1, 2, 3. Parts never share a file, so order does not change the result. Delete the zips afterwards.
6. `.htaccess`: (cPanel's editor saves it with CRLF line endings; that is harmless) the server's file contains a block cPanel manages (`# BEGIN cPanel-generated php ini directives` … `# END …`). Keep that block and replace everything else with `build/cpanel/.htaccess`.
7. Upload `tools/verify_deploy.php` to the document root, open `https://breez.germaineinstitute.ac.ke/verify_deploy.php`, confirm `"ok": true` with every file matching, then **delete it**.
8. Check every page over HTTPS on desktop and phone (see `docs/TESTING_REPORT.md`).

**Smaller updates.** Keep a copy of the `build/MANIFEST.sha256` that is live, rebuild, then `python tools/package_cpanel.py --update that-copy.sha256`. It writes `build/breez-update.zip` with only the new or changed files and the new manifest, and lists any file to delete on the server. It never includes `api/config.php`, so the server's email setting is kept. Back up, upload, extract it over the site, then run step 7 as usual.

### Rooms, pathways and dashboard release (deployed 2026-12-04, kept as the procedure for `--update` releases)

1. **Back up first.** Compress the document root to `~/breez-backups/site-YYYYMMDD-v3-before-rooms.zip`. Never overwrite an existing backup.
2. Run `python tools/package_cpanel.py --update <copy of the live MANIFEST.sha256>`. The update package carries:
   - the changed pages, `assets/` and `content`;
   - the new `manage/` folder: `index.html`, `manage.css`, `manage.js`, `.htaccess`, `site.json`, `photos.json`.

   It never includes `api/config.php`.
3. Upload the package, extract it over the site, then run `verify_deploy.php`. Delete the zip and the script afterwards.
4. Check the live site:
   - the Rooms page;
   - the booking prefill;
   - the WhatsApp hand-offs;
   - the Events prefill;
   - `/manage/` opens, and shows `X-Robots-Tag: noindex`.
5. **Optional (owner).** Limit `/manage/` to the hotel's IP address (`manage/.htaccess`), or protect it with cPanel Directory Privacy. The owner sets the password.

**Rollback.** Extract the backup taken before the release (latest: `site-20261208-v6-before-about-margins.zip`; to remove only the menu, delete the `menu/` folder), as below. The booking workflow (`book.html`, the WhatsApp and email hand-off, `api/enquiry.php`) is unchanged by this release apart from the new prefill links that lead into it.

### Rolling back

Delete the site files from the document root (keep `.well-known`, `cgi-bin`, `.user.ini`, `php.ini`), extract the most recent zip from `~/breez-backups/`, and restore the `.htaccess` from that backup.

### Switching on email delivery

`api/config.php` holds `'enabled' => false`. After the owner confirms the inbox (`thebreezhotel@gmail.com`, the address published on the site), set it to `true` in File Manager, or rebuild with `BREEZ_MAIL_ENABLED=1`. Then send one test enquiry marked TEST and confirm it arrives (check the spam folder the first time).

## Production hosting (backend — planned, Phase 3)

Backend hosting decision (shared PHP/MySQL hosting vs. a managed backend-as-a-service) is tracked in `docs/PRODUCT_DECISIONS.md` and is not yet made. Steps will be documented here once that decision is confirmed and Phase 3 begins, including environment variables kept out of Git, backups and rollback.
