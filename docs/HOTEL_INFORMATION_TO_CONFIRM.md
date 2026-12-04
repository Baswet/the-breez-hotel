# Hotel information: confirmed vs. to confirm — 2026-12-03

Source: `tools/build_site.py` (the live site's single content source), cross-checked against the brief. See also `docs/RESEARCH_NOTES.md`, which already documents a hotel-facts research method and keeps the full (unapproved) dossier outside this public repo.

## Confirmed — already live, consistent, and in use

| Fact | Value |
|---|---|
| Name | The Breez Hotel |
| Phone / WhatsApp | 0707 461 665 (+254 707 461 665) |
| Email | thebreezhotel@gmail.com |
| Location | Kisumu–Busia Road, Busia, western Kenya, near the Uganda border |
| Coordinates | 0.4564723, 34.1215845 |
| Room categories | Standard Single, Double Room, Deluxe Room, King Room (4 total) |
| Facilities | Two pools (main + kids'), restaurant, bar, meeting halls with projector, Wi-Fi throughout, secure on-site parking, gardens/lawns for events |
| Breakfast | Included per room (listed as such) |
| Enquiry model | WhatsApp-prepared-message + email fallback; explicitly **not** a confirmed booking |

## Still unconfirmed — the site already defers these correctly; do not fill them in without hotel sign-off

- **Room rates** — every room reads "On request."
- **Pool hours and any day-visitor charges** — site literally says "Ask reception."
- **Check-in / check-out times** — not stated anywhere.
- **Cancellation policy** — not stated.
- **Payment methods accepted** — not stated.
- **Event/conference capacities and equipment beyond "projector and Wi-Fi"** — not itemised.
- **Restaurant menu and operating hours** — not stated; copy consistently says "ask reception or send a WhatsApp."
- **Room spelling: "Breez" vs "Breeze"** — flagged previously in `docs/final-design-recommendation.md` ("sign says 'Breeze'; social media says 'Breez'") and still appears to be using "Breez" sitewide. Confirm this is settled, not just defaulted.
- **Naming: "Double Room" (code) vs "Standard Double" (brief's wording)** — pick one before a database gives room category names a second source of truth.

## Action needed from you (the owner)

This list doesn't block Phase 1 or the architecture/roadmap work, but it does block ever changing a room rate, pool hour, or policy away from "ask reception" / "on request." When you're ready, the fastest way to move these forward is a short written confirmation (even informal) covering: current rates per room category, pool hours + any charges, check-in/out times, and accepted payment methods — those four unblock the most follow-on work (rates display, FAQ content, reservation-record defaults).
