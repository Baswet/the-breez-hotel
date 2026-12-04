# Image source register

Generated 2026-12-04 from `tools/build_site.py` (STOCK) and the built pages (`build/cpanel/`). Re-run the snippet in `docs/CONTENT_MANAGEMENT.md` after any photo change.

## Classes

| Class | Count on the live build | Licence / permission | Rule |
|---|---|---|---|
| The Breez's own photographs | 86 | © The Breez Hotel; used with the hotel's permission (confirmed by the project owner, 26 Nov 2026) | Every room, pool, hall, garden and building photograph is the hotel's own |
| Illustrative stock photographs | 12 | Unsplash License or Pexels License; free commercial use, attribution given | Only for mood (food, drinks, linen); each carries an on-image label "not The Breez" and a credit, and is listed on `credits.html` |

**Never used as stock:** bedrooms presented as Breez rooms, the pool, halls, the building or staff. Those would imply the photograph shows The Breez.

## The 2026-12 expansion

The new room dossiers, comparison, packages and pathways use **only the hotel's own photographs** (16 room photographs across the four rooms). No new stock photograph was needed or added, so the share of hotel photography is unchanged (88 %). Where a room has fewer distinct photographs (the Double Room has three), the strip shows three rather than repeat one or borrow a stock bedroom.

**Gap list for the hotel** (photographs worth taking, in priority order): each room type's bathroom separately; the Deluxe and King rooms' air conditioning and views; breakfast as served; the restaurant at dinner; a hall set for a conference with people; the pool at opening time. Real photographs of these would replace the illustrative food photographs on the Dining page.

## Illustrative stock photographs in use

| File | Creator | Source | Licence | Pages |
|---|---|---|---|---|
| `group-dinner` | Jim Nyamao | Unsplash | Unsplash License (unsplash.com/license) | dining.html |
| `food-salmon-plate` | Casey Lee | Unsplash | Unsplash License (unsplash.com/license) | dining.html |
| `food-breakfast-bowls` | Monaz Hastam | Unsplash | Unsplash License (unsplash.com/license) | dining.html |
| `food-table-set` | Kamilla Isalieva | Unsplash | Unsplash License (unsplash.com/license) | dining.html |
| `food-overhead-plate` | Jametlene Reskp | Unsplash | Unsplash License (unsplash.com/license) | dining.html |
| `food-burger-fries` | Mike | Unsplash | Unsplash License (unsplash.com/license) | dining.html |
| `linen-coffee-eucalyptus` | Madison Inouye | Pexels | Pexels License (pexels.com/license) | index.html |
| `drink-mocktails-sunlit` | Anastase Maragos | Unsplash | Unsplash License (unsplash.com/license) | dining.html |
| `food-lunch-by-water` | Hameen Reynolds | Unsplash | Unsplash License (unsplash.com/license) | dining.html |
| `bedroom-sunlit-linen` | Isaac Martin | Unsplash | Unsplash License (unsplash.com/license) | rooms.html |
| `nightstand-honey-wood` | Ronnarit Jirathanyakorn | Unsplash | Unsplash License (unsplash.com/license) | rooms.html |
| `food-plate-teal` | Adriano Bragi | Pexels | Pexels License (pexels.com/license) | dining.html |

Not in use on the live build (kept in `assets/images/stock/` for reference): `woman-swimming-pool`, `pool-reading-lifestyle`, `kenya-lake-sunset`, `food-table-shared`, `rice-chicken-plate`, `waiter-serving`, `long-table-gathering`, `friends-lunch`, `food-sauce-pour`, `food-grilled-board`, `food-chicken-woodboard`, `drink-mango-juice`, `drink-three-juices`, `food-table-evening`, `food-fries-golden`.

## Process for a new stock photograph

1. Free licence only (Unsplash License or Pexels License; not Unsplash+). Record the photo page URL and the date checked.
2. Add it to `STOCK` in `tools/build_site.py` with the creator and source, and an `ALT` text that says "illustrative".
3. The build makes 800 and 1600 px WebP versions with fixed width and height, lazy loading, and the on-image label.
4. It appears on `credits.html` automatically. Add a row here.
