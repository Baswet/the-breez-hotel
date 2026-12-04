# The Breez Hotel — website

A hospitality website for **The Breez Hotel, Busia, Kenya**: rooms, dining, the pool, conferences and events, and reservation enquiries, designed mobile-first for guests travelling through Busia and the Kenya–Uganda border.

> **Status: live.** The production website is published at **https://baswet.github.io/the-breez-hotel/** (GitHub Pages, branch `gh-pages`).
> It is built from `src/` and `tools/build_site.py` into `site/`. Design research, the 26 experiments, the design laboratory and the three concepts remain in the repo as the record of how the final design was chosen.
>
> Booking, event and contact forms send a prepared message (with a reference number) to the hotel's WhatsApp **0707 461 665**, with email to **thebreezhotel@gmail.com** as the alternative. They are requests: the site does not show live availability or take payment.

## Build and deploy

```bash
python3 tools/build_site.py              # writes ./site (pages, images, sitemap, OG image)
cd site && python3 ../tools/check_pages.py *.html   # overflow + tap-target QA at 6 widths
```

Deploy by publishing the contents of `site/` to the `gh-pages` branch (see `docs/DEPLOYMENT_GUIDE.md`).

Source photographs (`assets/images/breez/`) stay out of Git; the web-sized copies the site needs are in `site/images/`, published with the hotel's permission.

![Concept illustrations: hotel exterior by day and at dusk, a guest room, a dining plate, a conference room and the pool](docs/images/concept-illustrations.webp)

*Original vector illustrations drawn for the design concepts. They stand in for photography until the hotel supplies approved photos, and are not pictures of the actual hotel.*

## Objectives

- Give guests a fast, clear way to see the rooms, pool, restaurant and conference spaces.
- Turn visits into **booking and quotation requests**, by form, phone and WhatsApp.
- Present the hotel honestly: only facilities, prices and policies confirmed by hotel management.
- Load quickly on ordinary phones and slow mobile connections.

## Design direction

Warm and welcoming, polished but true to a mid-range town hotel — not an imitation ultra-luxury resort. The palette comes from the building itself:

| Role | Colour | Hex |
| --- | --- | --- |
| Ground | Warm sand | `#F7F1E6` |
| Primary | Palm green | `#23402F` |
| Accent | Ochre | `#C98A2E` |
| Support | Terracotta | `#A8562F` |
| Detail | Pool blue | `#1F7F98` |

Editorial serif headings with a clean sans-serif body. Three homepage directions are being explored — see [docs/DESIGN_DIRECTION.md](docs/DESIGN_DIRECTION.md).

## Pages

| Page | Main content | Status |
| --- | --- | --- |
| Home | Cinematic cover, Book/Explore CTAs, mobile Call/WhatsApp/Book dock | Live |
| Rooms | Four room categories, comparison table, enquiry | Live |
| Pools | Main and kids' pools, garden | Live |
| Dining | Restaurant and bar | Live |
| Meetings & Events | Meeting halls, weddings/garden parties, quotation request | Live |
| Gallery | Filtered photo gallery with lightbox | Live |
| About | The hotel's story and setting | Live |
| Contact | Map, directions, phone, WhatsApp, enquiry form | Live |
| Book | Dated stay request, WhatsApp + email hand-off | Live |
| FAQ | Booking, check-in, payment, children, parking and more | **Not built yet** — see `docs/IMPLEMENTATION_ROADMAP.md` |

## Technology

Semantic **HTML**, **CSS** and **vanilla JavaScript**, no framework, no build-time dependency beyond Python — `tools/build_site.py` generates every page of `site/` from its own embedded content and image manifest. The site runs on ordinary static hosting (currently GitHub Pages). Enquiry forms work entirely on the page today (date checks, number of nights, WhatsApp-prepared message with a reference number, email fallback); they are not yet wired to a back end — see `docs/IMPLEMENTATION_ROADMAP.md` for that work.

The repository currently contains (on `main`/`heroes-v2`, the live branch):

```text
the-breez-hotel/
├── README.md
├── .gitignore
├── src/                    Source for the build: lab.html, css/, js/
├── site/                   Generated output actually deployed to gh-pages
├── assets/                 Design tokens, SVG illustrations, image sources
├── design/, design-references/, design-review/, design-laboratory/, concepts/
│                           Design research and the record of how the design was chosen
├── research/
│   └── design-experiments/ 26 standalone HTML/CSS experiments
├── backups/
├── docs/
│   ├── PROJECT_OVERVIEW.md, PROJECT_AUDIT.md, PRODUCT_DECISIONS.md,
│   │   IMPLEMENTATION_ROADMAP.md, HOTEL_INFORMATION_TO_CONFIRM.md
│   ├── DESIGN_DIRECTION.md, RESEARCH_NOTES.md, ASSETS_AND_LICENSING.md
│   ├── DEPLOYMENT_GUIDE.md, identity-studies/, research/, images/
└── tools/
    ├── build_site.py        Generates site/ from embedded content
    ├── check_pages.py       Responsive QA at 1920/1440/1024/768/390/360 px
    └── make_illustrations.py, make_botanical.py, make_rooms_art.py, brand_marks.py
```

## Getting started

Requirements: Git and Python 3 (only for the illustration script).

```bash
git clone https://github.com/Baswet/the-breez-hotel.git
cd the-breez-hotel

# Regenerate the concept illustrations into design/illustrations/
python3 tools/make_illustrations.py design/illustrations
```

Preview the already-built site with any static server, for example:

```bash
python3 -m http.server 8000 --directory site
```

## Roadmap

1. **Research** — hotel facts, social media, competitors, design references. *Done; findings held privately until the hotel approves them.*
2. **Design** — three homepage concepts, then one chosen direction (Casa Angelina/Bergen Harbour/Passalacqua-influenced). *Done — live on `gh-pages`.*
3. **Frontend build** — all pages, responsive layouts, gallery, menu, enquiry forms. *Done, except the FAQ page.*
4. **Back end** — enquiry storage, notifications, admin dashboard. *Planned — see `docs/IMPLEMENTATION_ROADMAP.md` and `docs/PRODUCT_DECISIONS.md` (hosting decision pending).*
5. **Launch** — only after hotel management approves content, photos and rates, and the back end is live. *Frontend preview already live on GitHub Pages; production-domain launch pending.*

## Content and assets

- No prices, facilities or policies are published until hotel management confirms them.
- Hotel photographs and the hotel's name are used only with the hotel's permission.
- Third-party assets and their licences are recorded in [docs/ASSETS_AND_LICENSING.md](docs/ASSETS_AND_LICENSING.md).

## Author

Built by [Emmanuel (Baswet)](https://github.com/Baswet).
