# Content management: one source and the dashboard

Updated 2026-12-04.

## One source

`content/site.json` holds every hotel fact the website states:
- rooms: names, descriptions, facts, amenities, photographs, rates;
- meal plans and extras;
- policies, pools, dining hours and menu;
- event occasions and packages;
- the notice line;
- photographs hidden from the gallery.

`tools/build_site.py` builds every page from it. Nothing is typed twice, and the dashboard edits this same file.

Every fact is `{"value": …, "status": …}`. Prices may also carry `"from"` and `"to"` (ISO dates).

| Status | Meaning | On the public site |
|---|---|---|
| `confirmed` | Supplied by the hotel | Yes |
| `approved` | Approved by the hotel in the dashboard | Yes |
| `listed` | Stated consistently by booking platforms, not yet confirmed | Yes, worded "as listed" |
| `proposed` | A recommendation (see `HOTEL_INFORMATION_RECOMMENDATIONS.md`) | **No** |
| `unknown` | No reliable source | **No.** The page shows a one-tap WhatsApp question instead |

A priced value is shown only when its status is shown **and** today falls between `from` and `to` (both optional).

## The dashboard

**Address:** `https://breez.germaineinstitute.ac.ke/manage/` (after the next deployment). Locally: `http://127.0.0.1:8765/manage/`.

It is not linked from any page. It is excluded from search engines by three measures:
- `<meta name="robots" content="noindex, nofollow">`;
- the `X-Robots-Tag` header;
- `robots.txt` on the temporary domain, which disallows everything.

### Sections

- **Overview.** What is on the site, what awaits approval, what is unknown, and unpublished changes. Each proposal has an **Approve** button.
- **Rooms.** Name, short line, description, best for, published, order. Facts with status. Amenities. Up to four photographs chosen from the hotel's own room photographs; the first leads.
- **Pricing.** Room rates (single and double use), meal plans, children and extra guests. Each has a status and optional effective dates.
- **Hotel information.** Check-in and check-out, reception, breakfast, Wi-Fi, parking, housekeeping, laundry, children, payment, cancellation, smoking, and the pools.
- **Gallery.** Every published photograph by category. A photograph can be hidden from the archive; stock photographs are marked.
- **Dining.** Hours, and menu items (section, dish, description, price, status).
- **Events.** Occasion names and descriptions, and package prices.
- **Website content.** The notice line above the header, with a link and dates.
- **Preview & publishing.** Changes since the last publish; preview links; Publish, Unpublish and restore points (the last 15); download or load the content file; discard the draft.

### What the demonstration does and does not do

This is the requested passwordless demonstration. It is deliberately safe:

- **Storage.** The draft, the published copy and the restore points are kept in the **browser's own storage** (localStorage). Nothing is sent to the server, so no visitor ever sees a change.
- **No guest data.** Nothing is read or stored about guests.
- **Destructive operations.**
  - Nothing can be deleted from the server.
  - "Discard", "Unpublish" and "Restore" keep a restore point first.
  - Amenities and menu items are hidden by status rather than deleted.
- **Preview.** Any page opened with `?preview=draft` or `?preview=published` shows the dashboard's values in that browser only, with a banner (`src/js/site.js`).
  - Preview updates values: rates, times and facts.
  - Changes to structure (a new room, the menu, hidden photographs, the notice) appear after the next build.

### Restricting access (recommended before wider use)

`/manage/.htaccess` has two commented lines.
1. Remove the `#` and put the hotel's public IP address in place of `0.0.0.0`.
2. Only that connection can then open the dashboard.

The alternative is cPanel → **Directory Privacy** on `manage`, with a password **set by the owner** (never by the developer and never written in this repository).

## Putting changes live (today)

1. In the dashboard: **Preview & publishing → Download the draft (JSON)**. Send `site.json` to the web team.
2. The developer replaces `content/site.json`, reviews `git diff`, and builds:
   ```
   BREEZ_TARGET=cpanel python tools/build_site.py
   python tools/build_site.py
   ```
3. The developer deploys with the update package (`DEPLOYMENT_GUIDE.md`):
   ```
   python tools/package_cpanel.py --update <deployed manifest>
   ```
   This ships only the changed pages and never overwrites `api/config.php`.

## Production publishing (next step, needs the owner's decision)

The planned production version keeps the dashboard and replaces browser storage with a small PHP endpoint, `manage/api.php`. It would:

- **Access.** Accept requests only behind Directory Privacy or the IP restriction, plus a CSRF token.
- **Validation.** Check the content against the schema: statuses, numbers and dates.
- **Versioning.** Save `content/site.json` with a timestamped copy in `manage/versions/`, which is outside the public pages.
- **Rebuild.** Trigger a rebuild.

The website is static, and the cPanel account runs PHP 7.4 without Python. Rebuilding can therefore happen in one of two ways:
- **(a)** the developer's machine pulls the saved file and deploys, as today; or
- **(b)** the pages read the published values at runtime from the saved file, using the same `data-c` hooks the preview uses, with the static text as the fallback.

Option (a) keeps every page fully static and search-friendly. It is the recommendation until the hotel updates content often.

## Files

| File | Role |
|---|---|
| `content/site.json` | The single source |
| `tools/build_site.py` | `shown()` and `fact()`; `manage()` copies the dashboard into the cPanel build together with `site.json` and `photos.json` |
| `src/manage/index.html`, `manage.css`, `manage.js`, `.htaccess` | The dashboard |
| `src/js/site.js` | Preview hydration (`?preview=`); the Rooms comparison, index and floating action |
| `docs/HOTEL_INFORMATION_TO_CONFIRM.md` | The owner's checklist |
| `docs/IMAGE_SOURCE_REGISTER.md` | Photograph sources and licences |
