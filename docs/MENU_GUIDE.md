# The Breez digital menu: how it works and how to run it

Public address: **https://breez.germaineinstitute.ac.ke/menu/** (temporary domain; when the hotel's own domain goes live, rebuild the QR cards with the new address).

## What a guest gets

- The full menu with photographs, prices, search ("chai", "fries" and "nyama" also work), category tabs and a dish sheet.
- **An order list that stays on the guest's phone.** It is a basket for choosing, not an order:
  the page says "Saved on this phone only… The kitchen has not received it". From the list the guest can
  - show it to the waiter (a large, plain view with an optional table or room number), or
  - send it to reception on WhatsApp (254707461665). That needs internet, and the page says so when offline. Reception confirms by reply.
  Nothing reaches the kitchen automatically. There are no payments.
- **Offline:** after one visit with internet, the phone keeps the whole menu (about 4.2 MB, saved in the background).
  If the connection drops, the menu, photographs and order list still open. The small pill at the top says "Offline ready" or "Offline · saved".
- **Updates:** when the menu changes, a guest online sees the new prices on the next visit, and phones that saved the old copy replace it
  (old saved copies are deleted). A guest who is offline keeps the last copy they saved until they are online again.

## Changing the menu

1. Edit `content/menu.json`: prices, names, descriptions, `"available": false` for a dish that is off today, `"version"` to today's date.
   When the hotel has approved the prices, set `"price_status": "approved"` to remove the "Prices are proposed" note.
2. `python tools/build_menu.py` (and `--local` for the Wi-Fi server).
3. `python tools/test_menu.py` with the local copy served (see `docs/DEPLOYMENT_GUIDE.md`); all checks must pass.
4. Deploy only the `menu/` folder (the packager does this) and run `verify_deploy.php` as usual.

New photographs: put the original in `assets/menu-src/`, add its source and licence to `assets/menu-src/SOURCES.json`, run `python tools/menu_images.py`.

## QR codes and printed cards

`python tools/menu_qr.py` writes to `build/menu-print/`:

| File | Use |
|---|---|
| `breez-menu-card.pdf` | One A6 card (105 × 148 mm): tables, reception, rooms, poolside |
| `breez-menu-cards-A4.pdf` | Four A6 cards on one A4 sheet with cut marks |
| `breez-menu-qr.png` / `.svg` | The QR code alone, for other print work (keep the cream border round it) |

The code is dark brown on cream with error correction level Q (it still scans with a quarter of it scuffed).
It was checked by decoding the printed card image. Print on matt card at 100 % (no "fit to page"), and test with two phones before printing many.
Laminated or in a table stand, the cards last longer by the pool.

## The hotel Wi-Fi edition (for when the internet is down)

The public menu already works offline **on phones that opened it before**. A guest who never opened it cannot load it
without internet. For that case the hotel can run its own copy on the hotel network:

- Needs: one computer that is always on and connected to the hotel router (an existing reception PC works;
  a Raspberry Pi is a small, cheap option). Python 3 must be installed. **No purchase has been made; ask before buying anything.**
- Set up:
  1. `python tools/build_menu.py --local`
  2. `python tools/menu_local_server.py` (port 80; it prints the address, for example `http://192.168.1.20/menu/`)
  3. In the router, give that computer a **fixed (reserved) address** so the QR code keeps working.
  4. `python tools/menu_qr.py --local-url http://<that address>/menu/` prints the "No internet? Join the hotel Wi-Fi, then scan" card.
  5. Make the server start with the computer (Windows Task Scheduler "At startup", or a systemd service on a Pi).
- It serves only the menu files: no logins, no orders, nothing is saved on the server. Phones on the guest Wi-Fi must be allowed to reach it
  (some routers isolate guests from each other; check "AP/client isolation").
- The Wi-Fi copy does not install itself on phones (browsers only allow that on https), so it needs the hotel Wi-Fi each time.
- Rebuild and restart it whenever the menu changes, or the Wi-Fi copy will show old prices.

## Ordering to the kitchen later (not built)

A real "send to kitchen" needs a small server the kitchen can see (a tablet or screen), with orders stored and marked received.
That would run on the same hotel computer as the Wi-Fi edition. Until it exists, the menu never says an order was sent.

## What was tested (7 December 2026)

See `docs/TESTING_REPORT.md`, section "Digital menu".
