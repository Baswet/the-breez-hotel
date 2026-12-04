# Security and privacy

Status, 2026-12-04. Covers what is built. The staff dashboard (not built) adds its own controls, specified in `docs/DATABASE_DESIGN.md`.

## Public website (static)

- No server-side code except the enquiry endpoint; no cookies, no analytics, no third-party scripts besides Google Fonts and the embedded Google Map (`referrerpolicy` set, lazy-loaded).
- Every form says what the details are for ("used only to answer this request") and that a request is not a booking.
- cPanel `.htaccess`: HTTPS redirect and HSTS, a Content Security Policy (only the site's own scripts, Google Fonts, the Google Maps embed; no plug-ins; framing only by itself), `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` (no camera, microphone or location), no directory listings.

## Enquiry endpoint (`src/api/enquiry.php`)

Follows the OWASP input-validation and email-injection guidance:

| Risk | Control |
|---|---|
| Spam relay / sending to arbitrary addresses | Recipient is fixed in `config.php`; nothing a visitor sends can change it. |
| Email header injection | Visitor text never enters a header except `Reply-To`, which must pass `FILTER_VALIDATE_EMAIL` (one address, no line breaks); the subject is base64-encoded. |
| Malformed or oversized input | Server-side allow-list of fields per form, length limits, control characters removed, dates, phone (9–15 digits) and guest counts checked again on the server. |
| Cross-site submission | Requests must come from the site's own origin (Origin/Referer host = Host). |
| Bots | Hidden `website` field must stay empty; a form submitted under 3 seconds after loading is refused. |
| Flooding | 5 submissions per 10 minutes and 20 per day per visitor; counters keyed by a salted hash of the address, stored outside the web root. |
| Leaking configuration | `api/.htaccess` blocks every file except `enquiry.php`; no secrets exist (the recipient is the hotel's public address). |
| Error details | Responses are short JSON codes; PHP errors go to the account's error log, never to the visitor. |

Personal data: nothing about the guest is stored on the server. The log (`breez-data/enquiries.log`, outside the web root) holds only time, reference, form type and outcome. The email goes to the hotel's inbox, where the hotel is responsible for it.

Sending is **off** (`'enabled' => false`) until the owner confirms that `thebreezhotel@gmail.com` is the right inbox; while off, the page uses the guest's own email app and WhatsApp, and never claims to have sent anything.

## Live address (temporary domain)

`breez.germaineinstitute.ac.ke` is the working website until the hotel's permanent domain is confirmed. It is excluded from search by three means: `X-Robots-Tag: noindex` on every response, a `noindex` meta tag on every page, and `robots.txt`. This stops indexing; it does **not** make the site private. The content is the same public content as the GitHub Pages site, so privacy is not required. If the owner wants it private, cPanel → **Directory Privacy** on the folder adds a password (set by the owner).

## Kenya Data Protection Act, 2019

The website collects only what is needed to answer a request (name, phone, optional email, the request), states the purpose at the point of collection, and stores nothing on the server. Before the staff dashboard stores enquiries, the hotel should: confirm a retention period, add a short privacy notice page naming the hotel as data controller with a contact for access/deletion requests, and consider registration with the ODPC as a data controller/processor if its turnover or staff thresholds apply.

## Scope notes

- Payments: none. No card or M-Pesa details are collected anywhere.
- Content Security Policy: set and tested (no violations on any page at desktop, tablet and phone widths). `style-src` allows inline style attributes, which the design uses for per-element values; scripts are not allowed inline.
