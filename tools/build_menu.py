"""Build the Breez restaurant menu, /menu/, from content/menu.json.

    python tools/build_menu.py                 -> build/cpanel/menu/       (the live website: https://breez.germaineinstitute.ac.ke/menu/)
    python tools/build_menu.py --local         -> build/menu-local/menu/   (the hotel Wi-Fi server: works with no internet at all)

The menu is a page of its own. It shares nothing with the hotel website at runtime: its own fonts, styles, script,
photographs and offline worker, all under /menu/. The page is complete without JavaScript (every dish and price is in
the HTML); the script adds search, the order list, the dish sheet and offline caching.
"""
import hashlib, html, json, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import brand_marks as BM  # noqa: E402

LOCAL = '--local' in sys.argv
SRC = ROOT / 'src' / 'menu'
OUT = (ROOT / 'build' / 'menu-local' / 'menu') if LOCAL else (ROOT / 'build' / 'cpanel' / 'menu')
HOST = 'https://breez.germaineinstitute.ac.ke'
WA_NUMBER = '254707461665'
MENU = json.loads((ROOT / 'content' / 'menu.json').read_text(encoding='utf-8'))
PHOTOS = json.loads((ROOT / 'assets' / 'menu-src' / 'SOURCES.json').read_text(encoding='utf-8'))
e = lambda s: html.escape(str(s), quote=True)


def money(v):
    return f'{v:,}'


def digest(b):
    return hashlib.sha256(b).hexdigest()[:10]


# ---------------------------------------------------------------- decorations (inline SVG, no requests)
LEAF = ('<svg class="leaf" viewBox="0 0 64 28" aria-hidden="true"><path d="M2 22 C 18 22, 30 18, 44 6" fill="none" stroke="currentColor" stroke-width="1.1"/>'
        '<path d="M44 6 C 52 2, 60 2, 62 4 C 60 10, 52 14, 44 6 Z" fill="none" stroke="currentColor" stroke-width="1"/>'
        '<path d="M30 15 C 30 8, 34 4, 40 2 C 40 9, 36 13, 30 15 Z M18 20 C 16 14, 18 9, 23 6 C 25 12, 22 17, 18 20 Z" fill="none" stroke="currentColor" stroke-width="1"/></svg>')
ICON = {
    'search': '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M16 16l5 5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    'bag': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 8h14l-1.2 12.2a1 1 0 0 1-1 .8H7.2a1 1 0 0 1-1-.8z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>',
    'plus': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6v12M6 12h12" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    'close': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    'down': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M6 13l6 6 6-6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}


def img(key, cls='', sizes='(min-width: 1000px) 30vw, 72vw', eager=False):
    p = PHOTOS[key]
    return (f'<img class="{cls}" src="img/{key}-s.webp" srcset="img/{key}-s.webp 520w, img/{key}.webp 1000w" sizes="{sizes}" '
            f'alt="{e(p["alt"])}" {"fetchpriority=high" if eager else "loading=lazy"} decoding="async" width="520" height="347">')


def item_html(it, cat):
    off = it.get('available') is False
    unit = f' <span class="it-u">{e(it["unit"])}</span>' if it.get('unit') else ''
    desc = f'<p class="it-d">{e(it["desc"])}</p>' if it.get('desc') else ''
    cam = ' <span class="it-cam" aria-label="photograph">◉</span>' if it.get('photo') else ''
    status = '<p class="it-off">Not available today</p>' if off else ''
    return (f'<li class="it{" is-off" if off else ""}" id="i-{e(it["id"])}" data-id="{e(it["id"])}">'
            f'<button type="button" class="it-open" data-open="{e(it["id"])}">'
            f'<span class="it-row"><span class="it-n">{e(it["name"])}{unit}{cam}</span><span class="it-dots" aria-hidden="true"></span>'
            f'<span class="it-p"><small>KES</small> {money(it["price"])}</span></span>{desc}{status}</button>'
            f'<button type="button" class="it-add" data-add="{e(it["id"])}" aria-label="Add {e(it["name"])} to your order list"{" disabled" if off else ""}>{ICON["plus"]}</button></li>')


def section_html(cat, n):
    photos = cat.get('photo', [])
    figs = ''.join(f'<figure class="cp cp-{i}">{img(k, "cp-img")}<figcaption>{e(PHOTOS[k]["alt"])}</figcaption></figure>' for i, k in enumerate(photos[:2]))
    drinks = cat['id'] in ('juices', 'cold', 'hot')
    return f'''
<section class="cat{' cat--drinks' if drinks else ''}{' cat--nophoto' if not photos else ''}" id="{e(cat['id'])}" aria-labelledby="h-{e(cat['id'])}">
  <header class="cat-h">
    <p class="cat-s">{e(cat.get('script', ''))}</p>
    <h2 id="h-{e(cat['id'])}"><span class="brush">{e(cat['name'])}</span></h2>
    <span class="cat-rule" aria-hidden="true"></span>{LEAF}
  </header>
  <div class="cat-b">
    {f'<div class="cat-ph">{figs}</div>' if figs else ''}
    <ul class="list" role="list">{''.join(item_html(it, cat) for it in cat['items'])}</ul>
  </div>
</section>'''


def page(css, js, version):
    cats = MENU['categories']
    feat_id = MENU['featured']['item']
    feat = next(i for c in cats for i in c['items'] if i['id'] == feat_id)
    chips = ''.join(f'<a class="chip" href="#{e(c["id"])}" data-cat="{e(c["id"])}">{e(c.get("short", c["name"]))}</a>' for c in cats)
    pending = MENU.get('price_status') != 'approved'
    credits = ''.join(
        f'<li><b>{e(p["alt"])}</b>: {e(p.get("creator") + ", " if p.get("creator") else "")}'
        f'<a href="{e(p.get("page") or p["file_url"])}" rel="noopener">{e(p["source"])}</a>, {e(p["license"])}</li>'
        for k, p in sorted(PHOTOS.items()))
    data = {'v': version, 'currency': 'KES', 'wa': WA_NUMBER, 'local': LOCAL,
            'items': {i['id']: {'n': i['name'], 'd': i.get('desc', ''), 'p': i['price'], 'u': i.get('unit', ''), 'c': c['id'],
                                'ph': i.get('photo', ''), 'alt': PHOTOS[i['photo']]['alt'] if i.get('photo') else '',
                                'off': i.get('available') is False} for c in cats for i in c['items']},
            'cats': {c['id']: c['name'] for c in cats}}
    canonical = '' if LOCAL else f'<link rel="canonical" href="{HOST}/menu/">'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Menu · The Breez Hotel, Busia</title>
<meta name="description" content="The Breez Hotel restaurant menu: breakfast, Kenyan favourites, grills, fish from the lake, snacks, desserts, fresh juices and hot drinks, with prices.">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#0e0c0a">
{canonical}
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/icon-192.png" type="image/png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="preload" href="fonts/cormorant-garamond-500.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{css}">
<script src="{js}" defer></script>
</head>
<body>
<a class="skip" href="#menu">Skip to the menu</a>
<div class="book">

<aside class="cover" aria-label="The Breez restaurant">
  <div class="cover-in">
    <div class="brand">
      {BM.pavilion('brand-emb')}
      <p class="brand-n">The Breez</p>
      <p class="brand-s"><span></span>Restaurant · Busia<span></span></p>
    </div>
    <h1 class="script"><span>Good food,</span><span>warm welcome</span></h1>
    <p class="orn" aria-hidden="true"><span></span>◆ ◆<span></span></p>
    <p class="meals">Breakfast <i>·</i> Lunch <i>·</i> Dinner</p>
    <figure class="plate">{img(feat['photo'], 'plate-img', '(min-width: 1000px) 36vw, 100vw', eager=True)}</figure>
    <div class="sig">
      <p class="sig-band"><span>{e(MENU['featured']['label'])}</span></p>
      <p class="sig-row"><span class="sig-n">{e(feat['name'])}</span><span class="sig-p"><small>KES</small> {money(feat['price'])}</span></p>
      <p class="sig-d">{e(feat['desc'])}</p>
      <button type="button" class="sig-add" data-add="{e(feat['id'])}">{ICON['plus']} Add to my order list</button>
    </div>
    <a class="cover-go" href="#menu">See the full menu {ICON['down']}</a>
    <p class="cover-foot">Food brings people together</p>
  </div>
</aside>

<main class="pages" id="menu" tabindex="-1">
  <div class="bar" role="navigation" aria-label="Menu sections">
    <div class="bar-top">
      <a class="bar-brand" href="#top" aria-label="The Breez · Menu, back to the top">{BM.pavilion('bar-emb')}<span>The Breez · Menu</span></a>
      <span class="net" id="net" role="status" aria-live="polite"></span>
      <button type="button" class="bar-btn" id="open-search" aria-label="Search the menu">{ICON['search']}</button>
      <button type="button" class="bar-btn bar-bag" id="open-order" aria-label="Your order list, 0 items">{ICON['bag']}<b id="bag-n" hidden>0</b></button>
    </div>
    <nav class="chips" aria-label="Categories">{chips}</nav>
  </div>

  <div class="title">
    <p class="title-m">Menu</p>
    <p class="title-s"><span></span>Kenyan &amp; continental kitchen<span></span></p>
    {'<p class="pending" role="note">Prices are proposed and still being confirmed by the hotel.</p>' if pending else ''}
  </div>

  {''.join(section_html(c, n) for n, c in enumerate(cats))}

  <footer class="end">
    <div class="end-box">
      <h2>Before you order</h2>
      <p>{e(MENU['note'])}</p>
    </div>
    <div class="end-box">
      <h2>Your order list</h2>
      <p>Tap <b>+</b> to keep a list of what you would like. It stays on this phone only: show it to your waiter, or send it to reception on WhatsApp. Nothing reaches the kitchen until a member of staff takes your order.</p>
    </div>
    <p class="end-orn" aria-hidden="true"><span></span>◆<span></span></p>
    <p class="end-n">The Breez Hotel · Kisumu–Busia Road, Busia</p>
    <details class="credits"><summary>Photograph credits</summary><p>Photographs show the style of each dish; plating at The Breez may differ. All are free to use under the licences named.</p><ul>{credits}</ul></details>
    <p class="end-v">Menu {e(MENU['version'])} · <span id="sw-state">{'Hotel Wi-Fi edition' if LOCAL else ''}</span></p>
  </footer>
</main>
</div>

<button type="button" class="tray" id="tray" hidden><span class="tray-n" id="tray-n"></span><span class="tray-t" id="tray-t"></span><span class="tray-go">View list</span></button>

<div class="sheet" id="sheet" role="dialog" aria-modal="true" aria-labelledby="sheet-n" hidden>
  <div class="sheet-bg" data-close></div>
  <div class="sheet-in">
    <button type="button" class="x" data-close aria-label="Close">{ICON['close']}</button>
    <figure class="sheet-ph" id="sheet-ph"></figure>
    <p class="sheet-c" id="sheet-c"></p>
    <h2 class="sheet-n" id="sheet-n"></h2>
    <p class="sheet-d" id="sheet-d"></p>
    <p class="sheet-p" id="sheet-p"></p>
    <div class="sheet-act">
      <div class="qty" role="group" aria-label="Quantity"><button type="button" data-q="-1" aria-label="One fewer">−</button><output id="sheet-q">1</output><button type="button" data-q="1" aria-label="One more">+</button></div>
      <button type="button" class="btn-gold" id="sheet-add">Add to my order list</button>
    </div>
  </div>
</div>

<div class="sheet" id="order" role="dialog" aria-modal="true" aria-labelledby="order-h" hidden>
  <div class="sheet-bg" data-close></div>
  <div class="sheet-in sheet-in--order">
    <button type="button" class="x" data-close aria-label="Close">{ICON['close']}</button>
    <h2 class="order-h" id="order-h">Your order list</h2>
    <p class="order-note"><b>Saved on this phone only.</b> The kitchen has not received it. Show it to your waiter, or send it to reception.</p>
    <ul class="order-list" id="order-list" role="list"></ul>
    <div class="order-empty" id="order-empty"><p class="script-s">Nothing here yet</p><p>Tap <b>+</b> beside any dish to add it.</p></div>
    <div class="order-foot" id="order-foot">
      <p class="order-total"><span>Total</span><b id="order-total"></b></p>
      <button type="button" class="btn-gold" id="show-waiter">Show to the waiter</button>
      <a class="btn-line" id="send-wa" href="#" target="_blank" rel="noopener">Send to reception on WhatsApp</a>
      <p class="order-small" id="wa-note">WhatsApp needs an internet connection.</p>
      <button type="button" class="btn-text" id="clear-order">Clear the list</button>
    </div>
  </div>
</div>

<div class="waiter" id="waiter" role="dialog" aria-modal="true" aria-labelledby="waiter-h" hidden>
  <button type="button" class="x" data-close aria-label="Close">{ICON['close']}</button>
  <p class="waiter-k">The Breez · order list</p>
  <h2 id="waiter-h">For the waiter</h2>
  <label class="waiter-t">Table or room <input id="table" inputmode="text" autocomplete="off" maxlength="12"></label>
  <ul id="waiter-list" role="list"></ul>
  <p class="waiter-total" id="waiter-total"></p>
  <p class="waiter-note">Not yet sent to the kitchen. Please take this order.</p>
</div>

<div class="search" id="search" role="dialog" aria-modal="true" aria-label="Search the menu" hidden>
  <div class="search-top">
    <label class="search-f">{ICON['search']}<input id="q" type="search" placeholder="Search: chicken, tea, fish…" autocomplete="off" enterkeyhint="search" aria-label="Search the menu"></label>
    <button type="button" class="btn-text" data-close>Close</button>
  </div>
  <p class="search-n" id="search-n" role="status" aria-live="polite"></p>
  <ul class="search-r list" id="search-r" role="list"></ul>
</div>

<p class="toast" id="toast" role="status" aria-live="polite" hidden></p>
<script type="application/json" id="menu-data">{json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')}</script>
</body>
</html>
'''


def icons(out):
    """App icons from the pavilion emblem, drawn by a headless browser (gold on espresso)."""
    from playwright.sync_api import sync_playwright
    svg = BM.pavilion('e').replace('<svg ', '<svg style="width:100%;height:100%" ')
    doc = ('<html><body style="margin:0">'
           '<div id="i" style="width:512px;height:512px;display:grid;place-items:center;'
           'background:radial-gradient(circle at 50% 38%,#3a2616,#120d09 72%);color:#d9b27c">'
           f'<div style="width:62%;height:62%">{svg}</div></div></body></html>')
    (out / 'icons').mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for size, name in [(512, 'icon-512.png'), (192, 'icon-192.png'), (180, 'apple-touch-icon.png')]:
            pg = b.new_page(viewport={'width': 512, 'height': 512}, device_scale_factor=size / 512)
            pg.set_content(doc)
            pg.locator('#i').screenshot(path=str(out / 'icons' / name))
            pg.close()
        b.close()


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    css = (SRC / 'fonts' / 'fonts.css').read_text(encoding='utf-8') + (SRC / 'menu.css').read_text(encoding='utf-8')
    js = (SRC / 'menu.js').read_text(encoding='utf-8')
    css_name, js_name = f'menu.{digest(css.encode())}.css', f'menu.{digest(js.encode())}.js'
    (OUT / css_name).write_text(css, encoding='utf-8')
    (OUT / js_name).write_text(js, encoding='utf-8')
    shutil.copytree(SRC / 'fonts', OUT / 'fonts', ignore=shutil.ignore_patterns('*.css'))
    used = {k for c in MENU['categories'] for k in c.get('photo', [])} | {i['photo'] for c in MENU['categories'] for i in c['items'] if i.get('photo')}
    (OUT / 'img').mkdir()
    for k in sorted(used):
        for s in ('', '-s'):
            shutil.copy2(SRC / 'img' / f'{k}{s}.webp', OUT / 'img' / f'{k}{s}.webp')
    icons(OUT)
    (OUT / 'manifest.webmanifest').write_text(json.dumps({
        'name': 'The Breez · Menu', 'short_name': 'Breez Menu', 'start_url': './', 'scope': './', 'display': 'standalone',
        'background_color': '#0e0c0a', 'theme_color': '#0e0c0a', 'description': 'The Breez Hotel restaurant menu',
        'icons': [{'src': 'icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                  {'src': 'icons/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any maskable'}]}, indent=1), encoding='utf-8')
    # version: everything the page shows
    # the page markup counts too, so a change to the builder alone still renews every phone's saved copy
    content_hash = digest(page(css_name, js_name, '').encode() + json.dumps(MENU, sort_keys=True).encode() + css.encode() + js.encode() + b''.join(
        (OUT / 'img' / f.name).read_bytes()[:4096] for f in sorted((OUT / 'img').iterdir())))
    (OUT / 'index.html').write_text(page(css_name, js_name, content_hash), encoding='utf-8')
    files = sorted(str(p.relative_to(OUT)).replace('\\', '/') for p in OUT.rglob('*') if p.is_file())
    precache = ['./'] + [f for f in files if f not in ('index.html',)]
    sw = (SRC / 'sw.js').read_text(encoding='utf-8').replace('__VERSION__', content_hash).replace('__PRECACHE__', json.dumps(precache, indent=0))
    (OUT / 'sw.js').write_text(sw, encoding='utf-8')
    if not LOCAL:
        shutil.copy2(SRC / 'htaccess', OUT / '.htaccess')
    size = sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file())
    print(f'menu {content_hash}: {len(files) + 1} files, {size / 1e6:.2f} MB -> {OUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
