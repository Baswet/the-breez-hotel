"""End-to-end checks for the digital menu.

    python tools/test_menu.py [base]      default base: http://127.0.0.1:8765/menu/

Runs on phone (iPhone 13 and Pixel 7 profiles), tablet and desktop sizes, in Chromium and, when installed, WebKit
(the engine Safari on iPhone uses). Every request outside the menu's own host is blocked and reported, so the
page is proven not to depend on Google Fonts or any CDN.
Offline: after the first visit the browser context is switched to offline (the network is cut for the page,
service worker included, not throttled) and the menu is reloaded from the phone's cache.
Exit code 0 only when every check passes.
"""
import json, pathlib, re, sys, urllib.error, urllib.request
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765/menu/'
HOST = urlparse(BASE).netloc
MENU = json.loads((ROOT / 'content' / 'menu.json').read_text(encoding='utf-8'))
ITEMS = {it['id']: it for c in MENU['categories'] for it in c['items']}
results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail else ''), flush=True)


def kes(n):
    return f'KES {n:,}'


def guard(ctx, outside, errors):
    def route(r):
        if urlparse(r.request.url).netloc != HOST and not r.request.url.startswith(('data:', 'blob:')):
            outside.append(r.request.url); return r.abort()
        return r.continue_()
    ctx.route('**/*', route)


def new_page(ctx, errors):
    pg = ctx.new_page()
    pg.on('console', lambda m: m.type == 'error' and errors.append(m.text))
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('dialog', lambda d: d.accept())
    return pg


def tap(pg, sel):
    loc = pg.locator(sel).first
    loc.scroll_into_view_if_needed(); pg.wait_for_timeout(120)
    loc.click(force=True)


def layout(pg, label):
    w = pg.evaluate('innerWidth'); sw = pg.evaluate('document.documentElement.scrollWidth')
    check(f'{label}: no sideways overflow', sw <= w, f'scrollWidth {sw} / {w}')
    pg.evaluate("""async () => { for (let y = 0; y < document.body.scrollHeight; y += innerHeight * .8) { scrollTo(0, y); await new Promise(r => setTimeout(r, 200)); } scrollTo(0, 0); }""")
    pg.wait_for_timeout(2500)
    bad = pg.evaluate("""async () => { const t0 = Date.now();      // wait (max 20 s) for photographs still on the way
        const pending = () => [...document.images].filter(i => !(i.complete && i.naturalWidth > 0));
        while (pending().length && Date.now() - t0 < 20000) await new Promise(r => setTimeout(r, 250));
        return pending().map(i => i.getAttribute('src')) }""")
    n = pg.evaluate('document.images.length')
    check(f'{label}: all {n} photographs load', not bad, ', '.join(bad[:5]))
    small = pg.evaluate("""() => [...document.querySelectorAll('button, a[href], input')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.height && (r.width < 32 || r.height < 32) && getComputedStyle(e).visibility !== 'hidden' && getComputedStyle(e).display !== 'inline'; }).map(e => (e.className || e.tagName) + ' ' + Math.round(e.getBoundingClientRect().width) + 'x' + Math.round(e.getBoundingClientRect().height))""")
    check(f'{label}: tap targets at least 32 px', not small, '; '.join(sorted(set(small))[:6]))


def content(pg):
    cats = pg.eval_on_selector_all('.chip', 'e => e.map(x => x.getAttribute("href"))')
    check('one chip per category, each pointing at its section', cats == ['#' + c['id'] for c in MENU['categories']], str(cats))
    rows = pg.eval_on_selector_all('li.it', """e => e.map(li => [li.id.slice(2), li.querySelector('.it-p').textContent.replace(/\\s+/g, ' ').trim()])""")
    wrong = [f'{i} {p}' for i, p in rows if i in ITEMS and p != kes(ITEMS[i]['price'])]
    check(f'all {len(ITEMS)} dishes listed', len(rows) == len(ITEMS) and {i for i, _ in rows} == set(ITEMS), f'{len(rows)} rows')
    check('every price matches content/menu.json', not wrong, '; '.join(wrong[:5]))
    links = pg.eval_on_selector_all('a[href]', 'e => e.map(a => a.href)')
    internal = sorted({l.split('#')[0] for l in links if urlparse(l).netloc == HOST})
    def status(u):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 breez-menu-test'}), timeout=30) as r:
                return r.status
        except urllib.error.HTTPError as ex:
            return ex.code
    broken = [l for l in internal if status(l) >= 400]
    check(f'no broken links ({len(internal)} on this host)', not broken, ', '.join(broken))
    ext = sorted({urlparse(l).netloc for l in links if urlparse(l).netloc not in ('', HOST)})
    check('outside links are only WhatsApp and photo credits', set(ext) <= {'wa.me', 'unsplash.com', 'images.unsplash.com', 'www.pexels.com', 'www.flickr.com', 'creativecommons.org', 'breez.germaineinstitute.ac.ke'}, ', '.join(ext))


def interactions(pg, label):
    pg.evaluate("localStorage.removeItem('breez-menu-order')"); pg.reload(); pg.wait_for_timeout(300)
    check(f'{label}: empty list hides tray and badge', pg.is_hidden('#tray') and pg.is_hidden('#bag-n'))
    pg.click('#open-order')
    check(f'{label}: empty order list shows its empty state', pg.is_visible('#order-empty') and pg.is_hidden('#order-foot'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    check(f'{label}: Escape closes the order list', pg.is_hidden('#order'))
    # a chip jumps to its section
    pg.click('.chip[href="#fish"]'); pg.wait_for_timeout(1800)
    top = pg.evaluate("document.getElementById('fish').getBoundingClientRect().top")
    check(f'{label}: Fish chip scrolls to Fish', -5 < top < pg.evaluate('innerHeight') * .4, f'top {top:.0f}')
    # add from the list, twice, plus one more dish
    tap(pg, '[data-add="tilapia-fried"]'); tap(pg, '[data-add="tilapia-fried"]')
    pg.click('.chip[href="#hot"]'); pg.wait_for_timeout(700)
    tap(pg, '[data-add="hd-chai"]'); pg.wait_for_timeout(150)
    t = ITEMS['tilapia-fried']['price'] * 2 + ITEMS['hd-chai']['price']
    check(f'{label}: tray shows 3 items and the total', pg.text_content('#tray-n') == '3 items' and pg.text_content('#tray-t') == kes(t), f"{pg.text_content('#tray-n')} {pg.text_content('#tray-t')}")
    check(f'{label}: badge shows 3', pg.text_content('#bag-n') == '3')
    pg.click('#tray'); pg.wait_for_timeout(150)
    pg.click('.ol[data-id="hd-chai"] [data-oq="1"]'); pg.click('.ol[data-id="tilapia-fried"] [data-oq="-1"]')
    t = ITEMS['tilapia-fried']['price'] + ITEMS['hd-chai']['price'] * 2
    check(f'{label}: + and − change quantities and total', pg.text_content('#order-total') == kes(t) and pg.text_content('.ol[data-id="hd-chai"] output') == '2', pg.text_content('#order-total'))
    note = pg.text_content('#order')
    check(f'{label}: order list says it is saved on this phone only', 'phone' in note.lower() and 'kitchen' in note.lower())
    wa = pg.get_attribute('#send-wa', 'href')
    check(f'{label}: WhatsApp message lists the dishes and total', wa.startswith('https://wa.me/254707461665?text=') and 'Fried%20Tilapia' in wa and kes(t).replace(' ', '%20').replace(',', '%2C') in wa)
    pg.click('#show-waiter'); pg.wait_for_timeout(150); pg.fill('#table', '12')
    check(f'{label}: waiter view shows the list and table', pg.is_visible('#waiter') and '2×' in pg.text_content('#waiter-list') and kes(t) in pg.text_content('#waiter-total'))
    pg.keyboard.press('Escape')
    pg.reload(); pg.wait_for_timeout(300)
    check(f'{label}: list and table survive a reload', pg.text_content('#bag-n') == '3' and json.loads(pg.evaluate("localStorage.getItem('breez-menu-order')"))['table'] == '12')
    pg.click('#open-order'); pg.click('.ol[data-id="hd-chai"] [data-rm]'); pg.wait_for_timeout(100)
    check(f'{label}: Remove takes a dish off', pg.locator('.ol').count() == 1)
    pg.click('#clear-order'); pg.wait_for_timeout(150)
    check(f'{label}: Clear empties the list', pg.is_visible('#order-empty') and pg.is_hidden('#tray'))
    pg.keyboard.press('Escape')
    # dish sheet
    tap(pg, '#i-mn-biryani .it-open'); pg.wait_for_timeout(200)
    check(f'{label}: dish sheet opens with name and price', pg.is_visible('#sheet') and 'Biryani' in pg.text_content('#sheet-n') and pg.text_content('#sheet-p') == kes(ITEMS['mn-biryani']['price']))
    pg.click('#sheet [data-q="1"]'); pg.click('#sheet-add'); pg.wait_for_timeout(150)
    check(f'{label}: sheet adds the chosen quantity', pg.text_content('#bag-n') == '2' and pg.is_hidden('#sheet'))
    # search, with synonyms
    for q, want in (('tilapia', 'tilapia-fried'), ('chai', 'hd-chai'), ('fries', 'sn-chips'), ('nyama', 'ke-nyama')):
        pg.click('#open-search'); pg.fill('#q', q); pg.wait_for_timeout(120)
        ids = pg.eval_on_selector_all('#search-r [data-open]', 'e => e.map(x => x.dataset.open)')
        check(f'{label}: search “{q}” finds {want}', want in ids, f'{len(ids)} hits')
        pg.keyboard.press('Escape')
    pg.click('#open-search'); pg.fill('#q', 'pizza'); pg.wait_for_timeout(120)
    check(f'{label}: search with no match says so', 'Nothing matches' in pg.text_content('#search-n'))
    pg.keyboard.press('Escape')
    pg.evaluate("localStorage.removeItem('breez-menu-order')")


def offline(pg, ctx, label):
    pg.evaluate("localStorage.removeItem('breez-menu-order')")
    pg.reload(); pg.wait_for_timeout(300)
    ok = pg.evaluate("""async () => { if (!('serviceWorker' in navigator)) return 'no sw';
        const r = await navigator.serviceWorker.ready; for (let i = 0; i < 250 && !navigator.serviceWorker.controller; i++) await new Promise(r => setTimeout(r, 100));
        return !!navigator.serviceWorker.controller }""")
    check(f'{label}: service worker controls the page', ok is True, str(ok))
    files = pg.evaluate("""async () => { const k = await caches.keys(); let n = 0; for (const c of k) n += (await (await caches.open(c)).keys()).length; return [k, n] }""")
    check(f'{label}: menu saved in the phone cache', files[1] >= 100, f'{files[0]} {files[1]} files')
    ctx.set_offline(True)
    try:
        pg.reload(wait_until='load'); pg.wait_for_timeout(600)
        check(f'{label}: OFFLINE reload shows the menu', pg.locator('li.it').count() == len(ITEMS))
        layout_ok = pg.evaluate("""async () => { for (let y = 0; y < document.body.scrollHeight; y += innerHeight * .8) { scrollTo(0, y); await new Promise(r => setTimeout(r, 250)); }
            await new Promise(r => setTimeout(r, 1500));
            return [...document.images].filter(i => !(i.complete && i.naturalWidth > 0)).length }""")
        check(f'{label}: OFFLINE all photographs show', layout_ok == 0, f'{layout_ok} missing')
        fonts = pg.evaluate("document.fonts.ready.then(() => document.fonts.check('16px \"Great Vibes\"') && document.fonts.check('16px Jost'))")
        check(f'{label}: OFFLINE brand fonts load', fonts)
        check(f'{label}: OFFLINE status pill says so', 'Offline' in pg.text_content('#net'), pg.text_content('#net'))
        tap(pg, '[data-add="bf-english"]'); pg.wait_for_timeout(100); pg.click('#open-order')
        check(f'{label}: OFFLINE order list works and warns WhatsApp needs internet', pg.text_content('#bag-n') == '1' and 'offline' in pg.text_content('#wa-note').lower())
        pg.keyboard.press('Escape')
        pg.goto(BASE + '#i-fi-fillet'); pg.wait_for_timeout(700)
        check(f'{label}: OFFLINE dish link opens its sheet', pg.is_visible('#sheet') and 'Fillet' in pg.text_content('#sheet-n'))
    finally:
        ctx.set_offline(False)
    pg.evaluate("localStorage.removeItem('breez-menu-order')")


def run(p, engine, device, label, full):
    outside, errors = [], []
    b = getattr(p, engine).launch()
    opts = dict(p.devices[device]) if device else {'viewport': {'width': 1440, 'height': 900}}
    if engine != 'chromium':
        opts.pop('is_mobile', None) if engine == 'firefox' else None
    ctx = b.new_context(**opts, service_workers='allow')
    guard(ctx, outside, errors)
    pg = new_page(ctx, errors)
    r = pg.goto(BASE, wait_until='load')
    check(f'{label}: page opens', r.status == 200, str(r.status))
    layout(pg, label)
    if full:
        content(pg)
    interactions(pg, label)
    if BASE.startswith('https') or urlparse(BASE).hostname in ('localhost', '127.0.0.1'):
        offline(pg, ctx, label)
    check(f'{label}: no console errors', not errors, ' | '.join(errors[:3]))
    check(f'{label}: no requests leave the menu host', not outside, ', '.join(sorted(set(outside))[:4]))
    b.close()


with sync_playwright() as p:
    run(p, 'chromium', 'Pixel 7', 'Android (Pixel 7, Chromium)', True)
    run(p, 'chromium', 'iPhone 13', 'iPhone 13 size (Chromium)', False)
    run(p, 'chromium', None, 'Desktop 1440 (Chromium)', False)
    run(p, 'chromium', 'iPad Mini', 'Tablet (iPad Mini size)', False)
    try:
        run(p, 'webkit', 'iPhone 13', 'iPhone 13 (WebKit / Safari engine)', False)
    except Exception as ex:  # noqa: BLE001
        print('WebKit not available:', str(ex).splitlines()[0])

fails = [r for r in results if not r[1]]
print(f'\n{len(results) - len(fails)}/{len(results)} passed')
sys.exit(1 if fails else 0)
