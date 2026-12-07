# The Breez digital menu: research, prices and photographs

Menu file: `content/menu.json` (version 2026-12-07). Status of every price: **recommended, awaiting the hotel's approval**.
The live page says so in a small pill under the title until `price_status` in `content/menu.json` is changed to `approved`.

## 1. What was found about The Breez itself

- No published Breez restaurant menu or price list was found online, and none is in this repository.
  The website's own content mentions a restaurant (breakfast, lunch and dinner, half board served in the restaurant or by the pool) and the location on the Kisumu–Busia Road in Busia town.
  The restaurant hours on the website are themselves still marked proposed, so the menu shows no opening hours.
- `docs/COMPETITOR_PRICE_COMPARISON.md` (earlier work) records meal supplements at comparable hotels of
  KES 900–1,600 for breakfast and KES 1,000–1,800 for lunch or dinner.
- Nothing on the menu claims a supplier, an origin (for example "Lake Victoria tilapia"), organic produce, a chef,
  halal status or facilities that were not verified. Descriptions say only what is on the plate.

## 2. Comparable menus consulted (December 2026)

| Place | Where / type | Prices noted (KES) | Source |
|---|---|---|---|
| Sky Beach Resort | Kisumu, lakeside resort | English breakfast 1,500; African breakfast 950; samosa 200; mandazi 150; sausages 200; pancakes 200; chips 250; masala chips 300; wings 500; fish fingers 500; whole fried tilapia 1,200; beef pilau 650; chapati 100; ugali 100; sukuma 150; managu 200; fruit salad 500; juice 200–250; water 1 L 100; tea 200–250; coffee 250–350; cocoa 250–280 | [skybeachresortkisumu.com/restaurant](https://www.skybeachresortkisumu.com/restaurant) |
| City Food Court | Kisumu, restaurant | Tilapia 800; fish fingers 580; beef wet fry 600; beef pilau 680; burgers 580; fruit salad 280–400; black coffee 200 | [cityfoodcourt.co.ke/menu](https://cityfoodcourt.co.ke/menu) |
| Westwood Hotel | Nyeri, 3-star town hotel | Soups 300; kachumbari 100; samosas (3) 200; club 350; fish fingers 350; chips 200; masala 250; beef stew 480; pilau 480; ¼ chicken 600; whole grilled chicken 1,250; biryani 600; tilapia 900; fillet 900; juice 250; soda 300 ml 100; water 100/150; tea 100–150 | [westwoodhotel.co.ke/restaurant](https://westwoodhotel.co.ke/restaurant/) |
| Mombasa Beach Hotel | Mombasa, 4-star resort | Wings and fries 690; ½ chicken 1,450; whole fish 1,700; fillet 1,150; ¼ chicken and chips 750; masala chips 350; samosas (3) 300; tea/coffee 200 | [mombasabeachhotel.com](https://mombasabeachhotel.com/main-course-menu-beach-hotel-coastal-international-cuisine/) |
| Sunset Hotel | Kisumu | Tilapia about 750 (search listing) | [sunsethotel.co.ke/restaurants](https://sunsethotel.co.ke/restaurants) |
| Eating like a local (travel guide, May 2026) | Kenya-wide street and local prices | Goat nyama choma ½ kg 500–800; tilapia 400–800; pilau 300–600; juice 150–250 | [travelwithmkay.co.ke](https://travelwithmkay.co.ke/eating-like-a-local-kenyan-food-guide/) |

Other Kisumu hotels appeared in search results with main courses of roughly KES 700–2,000, but without a menu page that could be checked, so they are not used.

## 3. How the prices were set

The Breez sits between a town hotel (Westwood) and a lakeside resort (Sky Beach): a hotel restaurant in Busia,
where guests compare with town restaurants but expect hotel portions and service. The rule used:

- **Kenyan staples and drinks** (ugali, chapati, tea, sodas, water, mandazi): at or just under the Kisumu hotel level,
  because guests know the town price. Soda 300 ml 100, tea 150, ugali 100, chapati 80.
- **Everyday mains** (stews, pilau, quarter chicken): KES 650–850, above town restaurants (480–680) and below resort pricing.
- **Fish**: whole fried tilapia 1,100 (Sky Beach 1,200, City Food Court 800, Westwood 900). It is the signature dish for a Busia hotel,
  so it is shown on the cover, but no claim is made about where the fish comes from.
- **Grills and nyama choma**: half chicken 1,200, goat ½ kg 1,100. Hotel level, well under the coastal resort (1,450).
- **Breakfast**: full English 950 and Kenyan 750, inside the KES 900–1,600 supplement range in the earlier comparison, below Sky Beach (1,500).
- **Desserts and juices**: KES 250–450, matching the Kisumu figures.

### Please confirm with the kitchen before approving

1. Every price (all 74 dishes are recommended, none is confirmed).
2. Dishes that depend on supply or skills: whole grilled tilapia, fish curry, omena, traditional vegetables (managu, kunde, saga), goat fry and nyama choma, matoke, spring rolls, biryani.
3. Portions written in descriptions: "three samosas", "six wings", "half a kilo", "quarter chicken", "two scoops".
4. Breakfast contents (arrowroot and sweet potato in the Kenyan breakfast; juice in the continental).
5. Which sides can be swapped (the menu note says ugali, rice, chips or chapati).
6. Anything not available: set `"available": false` on that dish and it shows "Not available today" and cannot be added.

## 4. Photographs

Rules followed: one photograph per dish, never reused for a different dish; only licences that allow commercial use;
files stored on the hotel's own server (`menu/img/`), nothing loaded from the photo sites. Where no good, matching photograph
was found (Kenyan breakfast, matoke, traditional vegetables, omena, ugali with beef, chips masala), the dish is shown without one rather than with a misleading picture.
The Unsplash and Pexels licences need no credit, but every photograph is still credited in the menu footer; the Flickr photograph (CC BY 2.0) requires it.
Photos are colour-graded together (`tools/menu_images.py`) so the menu looks like one shoot; the originals are in `assets/menu-src/` (not committed).

| Key | Photograph | Used for | Source | Licence |
|---|---|---|---|---|
| `beef-fry` | Fried beef with peppers | Beef Dry Fry | [Unsplash](https://images.unsplash.com/photo-1604908177453-7462950a6a3b) | [Unsplash License](https://unsplash.com/license) |
| `beef-stew` | Stewed beef with rice | Beef Stew with Rice | [Unsplash](https://images.unsplash.com/photo-1773620494047-50cb58f59bc5) | [Unsplash License](https://unsplash.com/license) |
| `biryani` | Chicken biryani | Main Courses (section), Chicken Biryani | [Unsplash](https://images.unsplash.com/photo-1631515243349-e0cb75fb8d3a) | [Unsplash License](https://unsplash.com/license) |
| `burger` | Beef burger and chips | Snacks & Sandwiches (section), Beef Burger | [Unsplash](https://images.unsplash.com/photo-1551782450-17144efb9c50) | [Unsplash License](https://unsplash.com/license) |
| `cake` | Slice of chocolate cake | Slice of Cake | [Unsplash](https://images.unsplash.com/photo-1768260731727-275f15ed2556) | [Unsplash License](https://unsplash.com/license) |
| `chai` | Tea with milk | Hot Drinks (section), Kenyan Tea | [Unsplash](https://images.unsplash.com/photo-1541161284823-be8c6571a945) | [Unsplash License](https://unsplash.com/license) |
| `chapati` | Chapati with bean stew | Chapati and Beans | [Flickr via Openverse](https://www.flickr.com/photos/94549249@N00/4047222887) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |
| `chicken-burger` | Fried chicken burger | Chicken Burger | [Unsplash](https://images.unsplash.com/photo-1637710847214-f91d99669e18) | [Unsplash License](https://unsplash.com/license) |
| `chicken-chips` | Fried chicken and chips | Chicken and Chips | [Unsplash](https://images.unsplash.com/photo-1580217593608-61931cefc821) | [Unsplash License](https://unsplash.com/license) |
| `club` | Club sandwich and chips | Club Sandwich | [Unsplash](https://images.unsplash.com/photo-1676300184084-de35d56a9a70) | [Unsplash License](https://unsplash.com/license) |
| `cocoa` | Hot chocolate | Hot Chocolate | [Unsplash](https://images.unsplash.com/photo-1517578239113-b03992dcdd25) | [Unsplash License](https://unsplash.com/license) |
| `coffee` | Coffee | Hot Drinks (section), White Coffee | [Unsplash](https://images.unsplash.com/photo-1506372023823-741c83b836fe) | [Unsplash License](https://unsplash.com/license) |
| `continental` | Croissants and bread with milk | Continental Breakfast | [Unsplash](https://images.unsplash.com/photo-1612366747681-e4ca6992b1e9) | [Unsplash License](https://unsplash.com/license) |
| `dawa` | Hot lemon and ginger | Dawa | [Unsplash](https://images.unsplash.com/photo-1682530016867-6fcc63df0cfb) | [Unsplash License](https://unsplash.com/license) |
| `eggs` | Fried eggs | Eggs and Toast | [Unsplash](https://images.unsplash.com/photo-1582169505937-b9992bd01ed9) | [Unsplash License](https://unsplash.com/license) |
| `english` | Full English breakfast | Breakfast (section), Full English Breakfast | [Unsplash](https://images.unsplash.com/photo-1655979283362-535e6a167a53) | [Unsplash License](https://unsplash.com/license) |
| `fillet` | Fish fillet with lemon | Fish (section), Fish Fillet | [Unsplash](https://images.unsplash.com/photo-1597692493640-b70139c9e4ed) | [Unsplash License](https://unsplash.com/license) |
| `fish-curry` | Fish curry | Fish Curry | [Unsplash](https://images.unsplash.com/photo-1626508035297-0cd27c397d67) | [Unsplash License](https://unsplash.com/license) |
| `fishfingers` | Fried fish and chips | Fish Fingers and Chips | [Unsplash](https://images.unsplash.com/photo-1697748836791-9ddf7e616ece) | [Unsplash License](https://unsplash.com/license) |
| `fries` | Chips | Snacks & Sandwiches (section), Chips | [Unsplash](https://images.unsplash.com/photo-1630384060421-cb20d0e0649d) | [Unsplash License](https://unsplash.com/license) |
| `fruit` | Plate of cut fruit | Fresh Fruit Plate | [Unsplash](https://images.unsplash.com/photo-1641642399576-487909d0ddbc) | [Unsplash License](https://unsplash.com/license) |
| `fruit-salad` | Fruit salad | Desserts (section), Fruit Salad | [Unsplash](https://images.unsplash.com/photo-1631718051263-c567dca19362) | [Unsplash License](https://unsplash.com/license) |
| `githeri` | Beans and maize | Githeri | [Pexels](https://www.pexels.com/photo/37099771/) | [Pexels License](https://www.pexels.com/license/) |
| `goat` | Fried meat being served | Goat Fry | [Pexels](https://www.pexels.com/photo/6210451/) | [Pexels License](https://www.pexels.com/license/) |
| `grilled-chicken` | Grilled chicken | Main Courses (section), Grilled Half Chicken | [Unsplash](https://images.unsplash.com/photo-1777891258069-454e66f8bedc) | [Unsplash License](https://unsplash.com/license) |
| `icecream` | Ice cream | Desserts (section), Ice Cream | [Unsplash](https://images.unsplash.com/photo-1597249536924-b226b1a1259d) | [Unsplash License](https://unsplash.com/license) |
| `mandazi` | Mandazi on a plate | Breakfast (section), Mandazi | [Pexels](https://www.pexels.com/photo/36675787/) | [Pexels License](https://www.pexels.com/license/) |
| `mango` | Mango juice | Mango | [Unsplash](https://images.unsplash.com/photo-1546173159-315724a31696) | [Unsplash License](https://unsplash.com/license) |
| `nyama-choma` | Roast meat platter | Kenyan Favourites (section), Nyama Choma | [Pexels](https://www.pexels.com/photo/36968587/) | [Pexels License](https://www.pexels.com/license/) |
| `pancakes` | Stack of pancakes | Pancakes | [Unsplash](https://images.unsplash.com/photo-1541288097308-7b8e3f58c4c6) | [Unsplash License](https://unsplash.com/license) |
| `passion` | Passion fruit | Fresh Juices (section), Passion | [Unsplash](https://images.unsplash.com/photo-1604495772376-9657f0035eb5) | [Unsplash License](https://unsplash.com/license) |
| `pilau` | Rice cooked with meat | Beef Pilau | [Unsplash](https://images.unsplash.com/photo-1634324092526-91f5e878b72f) | [Unsplash License](https://unsplash.com/license) |
| `pineapple` | Pineapple juice | Pineapple | [Unsplash](https://images.unsplash.com/photo-1705246535138-953e01125cb0) | [Unsplash License](https://unsplash.com/license) |
| `salad` | Garden salad | Garden Salad | [Unsplash](https://images.unsplash.com/photo-1667657682263-86e924b34fd9) | [Unsplash License](https://unsplash.com/license) |
| `samosa` | Samosas | Starters & Light Bites (section), Beef Samosas | [Unsplash](https://images.unsplash.com/photo-1601050690597-df0568f70950) | [Unsplash License](https://unsplash.com/license) |
| `sausages` | Grilled sausages | Sausages | [Unsplash](https://images.unsplash.com/photo-1624772398061-bbfa87ec6b5a) | [Unsplash License](https://unsplash.com/license) |
| `soda` | Soft drinks | Soft Drinks & Water (section), Soda | [Unsplash](https://images.unsplash.com/photo-1568657624422-1b8713e79461) | [Unsplash License](https://unsplash.com/license) |
| `soup-chicken` | Chicken broth | Chicken Soup | [Unsplash](https://images.unsplash.com/photo-1652088079703-38f4a8d6b981) | [Unsplash License](https://unsplash.com/license) |
| `soup-veg` | Vegetable soup | Vegetable Soup | [Unsplash](https://images.unsplash.com/photo-1643786661490-966f1877effa) | [Unsplash License](https://unsplash.com/license) |
| `springroll` | Fried spring rolls | Vegetable Spring Rolls | [Unsplash](https://images.unsplash.com/photo-1787273670681-b1886c2807a3) | [Unsplash License](https://unsplash.com/license) |
| `tilapia` | Fried tilapia with lime | Fish (section), Whole Fried Tilapia | [Pexels](https://www.pexels.com/photo/33649028/) | [Pexels License](https://www.pexels.com/license/) |
| `tilapia-grill` | Grilled whole fish on banana leaf | Grilled Tilapia | [Unsplash](https://images.unsplash.com/photo-1718942899999-b3da4177ee2a) | [Unsplash License](https://unsplash.com/license) |
| `toastie` | Toasted sandwich | Toasted Cheese and Tomato | [Unsplash](https://images.unsplash.com/photo-1528736235302-52922df5c122) | [Unsplash License](https://unsplash.com/license) |
| `ugali` | Ugali with fish stew and beans | Kenyan Favourites (section) | [Pexels](https://www.pexels.com/photo/37100094/) | [Pexels License](https://www.pexels.com/license/) |
| `water` | Glass of water | Mineral Water | [Unsplash](https://images.unsplash.com/photo-1763619814029-fb9763f509c8) | [Unsplash License](https://unsplash.com/license) |
| `watermelon` | Watermelon juice | Fresh Juices (section), Watermelon | [Unsplash](https://images.unsplash.com/photo-1579503739626-d1cfa5cba7fa) | [Unsplash License](https://unsplash.com/license) |
| `wings` | Chicken wings with a dip | Starters & Light Bites (section), Chicken Wings | [Unsplash](https://images.unsplash.com/photo-1527477396000-e27163b481c2) | [Unsplash License](https://unsplash.com/license) |
| `yoghurt` | Yoghurt with fruit | Yoghurt and Fruit | [Unsplash](https://images.unsplash.com/photo-1530259152377-3a014e1092e0) | [Unsplash License](https://unsplash.com/license) |
