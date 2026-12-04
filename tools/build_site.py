#!/usr/bin/env python3
"""Build the production website for The Breez Hotel into ./site.

Static HTML, one shared stylesheet (src/css/site.css) and script (src/js/site.js).
Facts used on the pages are limited to what the hotel's own channels confirm
(see docs/final-design-recommendation.md). Room categories and features are shown
"as listed on Booking.com"; rates, capacities, menus and hours are "on request".

Run:  python3 tools/build_site.py                        # GitHub Pages build into ./site
      BREEZ_TARGET=cpanel python3 tools/build_site.py   # cPanel build into ./build/cpanel
"""
import brand_marks as BM
import html, json, os, shutil, datetime, urllib.parse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
# BREEZ_TARGET=cpanel builds the live site into build/cpanel/ for cPanel: served from the domain root, with .htaccess,
# its own address in canonical/Open Graph/sitemap, no design lab, and kept out of search results until the hotel's
# permanent domain is confirmed. The default target is the GitHub Pages preview.
TARGET = os.environ.get('BREEZ_TARGET', 'pages')
BREEZ_HOST = os.environ.get('BREEZ_HOST', 'breez.germaineinstitute.ac.ke')
BASE_URL = f'https://{BREEZ_HOST}/' if TARGET == 'cpanel' else 'https://baswet.github.io/the-breez-hotel/'
OUT = ROOT / ('build/cpanel' if TARGET == 'cpanel' else 'site')
SERVE_PATH = '/' if TARGET == 'cpanel' else '/the-breez-hotel/'
TODAY = datetime.date.today().isoformat()

PHONE_DISPLAY = '0707 461 665'
TEL = 'tel:+254707461665'
WA = 'https://wa.me/254707461665'
from urllib.parse import quote as _q
def wa(msg):
    """A WhatsApp link to reception with the opening line already written, so the visitor only presses send."""
    return f'{WA}?text={_q(msg)}'
EMAIL = 'thebreezhotel@gmail.com'
FB = 'https://www.facebook.com/TheBreezhotelofficial'
TT = 'https://www.tiktok.com/@thebreezhotelbusia'
ADDRESS = 'Kisumu–Busia Road, Busia, Kenya'
# Verified 26 Nov 2026 against the Google Maps place 'The Breez Hotel, Busia' (Kisumu–Busia Road)
GEO = (0.4564723, 34.1215845)
MAP_EMBED = 'https://maps.google.com/maps?q=0.4564723,34.1215845&z=16&output=embed'
MAP_PLACE = 'https://www.google.com/maps/place/The+Breez+Hotel+,+Busia/@0.4564723,34.1215845,17z'
MAP_LINK = 'https://www.google.com/maps/dir/?api=1&destination=0.4564723,34.1215845'   # opens turn-by-turn directions to the gate, in the Maps app on phones

# Photos not published: identifiable guests without recorded consent, and seasonal decor.
EXCLUDE = {'guests-lunch-garden-terrace', 'wedding-party-courtyard', 'wedding-marquee-guests',
           'reception-christmas', 'lobby-christmas', 'bed-towel-art', 'building-palms-umbrellas', 'grilled-chicken'}

STOCK = {  # key: (photographer, unsplash photo id or page)
    'woman-swimming-pool': ('Leilani Angel', 'Unsplash'),
    'pool-reading-lifestyle': ('Abby Thompson', 'Unsplash'),
    'kenya-lake-sunset': ('Tony Samuel Gachie', 'Unsplash'),
    'food-table-shared': ('Annie Spratt', 'Unsplash'),
    'rice-chicken-plate': ('Takashi Miyazaki', 'Unsplash'),
    'group-dinner': ('Jim Nyamao', 'Unsplash'),
    'waiter-serving': ('Kate Townsend', 'Unsplash'),
    'long-table-gathering': ('Lisa Marie Theck', 'Unsplash'),
    'friends-lunch': ('Sweet Life', 'Unsplash'),
    'food-salmon-plate': ('Casey Lee', 'Unsplash'),
    'food-sauce-pour': ('Urban Gyllström', 'Unsplash'),
    'food-grilled-board': ('Mark DeYoung', 'Unsplash'),
    'food-chicken-woodboard': ('Bayu Syaits', 'Unsplash'),
    'drink-mango-juice': ('Sam Hojati', 'Unsplash'),
    'drink-three-juices': ('Dhiren Maru', 'Unsplash'),
    'food-breakfast-bowls': ('Monaz Hastam', 'Unsplash'),
    'food-table-evening': ('Jay Wennington', 'Unsplash'),
    'food-table-set': ('Kamilla Isalieva', 'Unsplash'),
    'food-overhead-plate': ('Jametlene Reskp', 'Unsplash'),
    'food-fries-golden': ('Pixzolo Photography', 'Unsplash'),
    'food-burger-fries': ('Mike', 'Unsplash'),
    'linen-coffee-eucalyptus': ('Madison Inouye', 'Pexels'),
    'drink-mocktails-sunlit': ('Anastase Maragos', 'Unsplash'),
    'food-lunch-by-water': ('Hameen Reynolds', 'Unsplash'),
    'bedroom-sunlit-linen': ('Isaac Martin', 'Unsplash'),               # unsplash.com/photos/wH2aFGo-Rt0
    'nightstand-honey-wood': ('Ronnarit Jirathanyakorn', 'Unsplash'),   # unsplash.com/photos/DeYym9Ji6LI
    'food-plate-teal': ('Adriano Bragi', 'Pexels'),                    # pexels.com/photo/food-on-plate-24289165 (Dining opening)
}

LICENSES = {'Unsplash': 'https://unsplash.com/license', 'Pexels': 'https://www.pexels.com/license/'}

ALT = {
    'food-plate-teal': 'A plated shrimp starter on a teal plate, warm evening light (illustrative photograph, not The Breez)',
    'building-palms-pool-court': 'The Breez Hotel building rising behind palms and the pool court',
    'building-palms-umbrellas': 'Hotel building with palms and poolside umbrellas',
    'main-building-facade': 'Main building facade of The Breez Hotel',
    'tower-and-terrace': 'The hotel tower above the terrace',
    'tower-and-terrace-tall': 'The hotel tower above the terrace',
    'wing-and-garden': 'Guest wing beside the garden',
    'entrance-gate': 'Entrance gate of the hotel on the Kisumu–Busia Road',
    'sign-the-breeze-hotel-karibu': 'Carved stone sign at the hotel reading “The Breeze Hotel — Karibu”',
    'gate-sign-crop': 'Hotel name sign at the gate',
    'i-love-the-breez-sign': '“I love The Breez” sign at the hotel',
    'wall-sign-i-love-the-breez': '“I love The Breez” wall sign',
    'vip-lounge-tower-kids-pool': 'VIP lounge and tower beside the kids’ pool',
    'cottage-courtyard-swing': 'Garden swing in the cottage courtyard',
    'courtyard-fountain-gazebos': 'Courtyard fountain with gazebos',
    'courtyard-fountain-tent': 'Courtyard fountain with an events tent',
    'courtyard-lawn-fountain': 'Lawn and fountain in the courtyard',
    'gazebo-flowerbeds': 'Gazebo among flowerbeds',
    'gazebo-cypress': 'Gazebo framed by cypress trees',
    'gazebo-cypress-2': 'Gazebo and cypress trees in the garden',
    'cottages-lawn': 'Cottages facing the lawn',
    'gazebo-garden': 'Garden gazebo',
    'fountain-seating': 'Seating beside the fountain',
    'gazebo-steps': 'Steps up to a garden gazebo',
    'garden-gazebo-roof': 'Thatched gazebo roof in the garden',
    'walkway-cottages': 'Walkway between the cottages',
    'fountain-lawn-swing': 'Fountain, lawn and swing',
    'cypress-cottage': 'Cottage behind cypress trees',
    'pool-umbrellas-above': 'Pool and umbrellas seen from above',
    'pool-terrace-kids-pool': 'Pool terrace with the kids’ pool',
    'pool-aerial': 'Aerial view of the swimming pool',
    'poolside-tables': 'Tables beside the pool',
    'pool-garden-view': 'Pool with garden view',
    'pool-lawn-view': 'Pool beside the lawn',
    'pool-top-down': 'Pool water seen from above',
    'pool-lanes': 'Pool lanes in sunlight',
    'pool-lanes-2': 'Pool lanes',
    'pool-lanes-3': 'Pool lanes and deck',
    'pool-loungers': 'Loungers along the pool',
    'pool-fence-umbrellas': 'Pool fence and umbrellas',
    'kids-pool-umbrellas': 'Kids’ pool with umbrellas',
    'kids-pool-building': 'Kids’ pool in front of the building',
    'room-four-poster-window': 'Guest room with four-poster bed by the window',
    'room-four-poster-2': 'Guest room with four-poster bed',
    'room-fridge-tv': 'Guest room with fridge and TV',
    'room-grey-bedding': 'Guest room with grey bedding',
    'room-desk-armchair': 'Guest room with desk and armchair',
    'room-portrait': 'Guest room',
    'room-net-portrait': 'Bed with mosquito net',
    'room-vanity': 'Room vanity and mirror',
    'room-tv-fridge': 'TV and fridge in a guest room',
    'single-room': 'Single guest room',
    'room-desk': 'Writing desk in a guest room',
    'room-double': 'Double guest room',
    'bed-detail': 'Made bed detail',
    'bed-towel-art': 'Towel art on a made bed',
    'bed-towel-art-2': 'Towel art welcome on the bed',
    'bathroom-toilet-basin': 'En-suite bathroom basin',
    'bathroom-shower': 'En-suite shower',
    'lounge-rattan-sofas': 'Lounge with rattan sofas',
    'lounge-rattan-2': 'Rattan lounge seating',
    'veranda-corridor': 'Veranda corridor',
    'entrance-lobby': 'Hotel entrance lobby',
    'hall-classroom-setup': 'Meeting hall in classroom set-up',
    'hall-gold-cloths': 'Hall dressed with gold cloths',
    'hall-red-skirting': 'Hall with red table skirting',
    'hall-classroom-2': 'Meeting hall, classroom layout',
    'hall-banquet-gold': 'Banquet set-up in gold',
    'hall-banquet-red': 'Banquet set-up in red',
    'hall-projector': 'Meeting hall with projector',
    'hall-theatre-grey': 'Hall in theatre set-up',
    'hall-banquet-2': 'Banquet set-up',
    'hall-screen': 'Hall with projection screen',
    'poolside-meal-juice': 'Meal and fresh juice served by the pool',
    'restaurant-interior-blue': 'Restaurant interior',
    'bar-counter-stools': 'Bar counter and stools',
    'bar-ice-buckets': 'Bar with ice buckets',
    'bar-shelves': 'Bar shelves',
    'buffet-samosa-chapati': 'Buffet table',
    'roast-meat': 'Roast meat from the kitchen',
    'stew-plate': 'Plate from the kitchen',
    'grilled-chicken': 'Grilled chicken from the kitchen',
    'buffet-decor': 'Decorated buffet',
    'tent-wedding-setup': 'Wedding tent set-up on the grounds',
    'tent-buffet-line': 'Buffet line inside an events tent',
    'marquee-lawn': 'Marquee on the lawn',
    'garden-party-setup': 'Garden party set-up',
    'garden-party-balloons': 'Garden party with balloons',
    'tent-red-white': 'Red and white events tent',
    'staff-team-welcome': 'The Breez Hotel team',
    'woman-swimming-pool': 'A swimmer floating in a pool',
    'pool-reading-lifestyle': 'Reading by a pool',
    'kenya-lake-sunset': 'Sunset over a Kenyan lake',
    'food-table-shared': 'A shared table of dishes',
    'rice-chicken-plate': 'A plate of rice and chicken',
    'group-dinner': 'Friends laughing over dinner',
    'waiter-serving': 'A waiter carrying drinks',
    'long-table-gathering': 'A long table gathering',
    'friends-lunch': 'Friends sharing lunch',
    'food-salmon-plate': 'A plated fish dish with fresh vegetables',
    'food-sauce-pour': 'A chef finishing a plated dish with sauce',
    'food-grilled-board': 'Grilled chicken and vegetables on a wooden board',
    'food-chicken-woodboard': 'Grilled chicken served on a wooden platter',
    'drink-mango-juice': 'Fresh mango juice with lime',
    'drink-three-juices': 'Three fresh fruit juices',
    'food-breakfast-bowls': 'A breakfast table seen from above',
    'food-table-evening': 'Plates and glasses on an evening dinner table',
    'food-table-set': 'A dinner table set with plates and glasses',
    'food-overhead-plate': 'A plated dish seen from above',
    'food-fries-golden': 'Golden fries with a dipping sauce',
    'food-burger-fries': 'A burger with fries in a steel cup',
    'linen-coffee-eucalyptus': 'A cup of black coffee and a sprig of eucalyptus on white bed linen',
    'drink-mocktails-sunlit': 'Fruit mocktails in afternoon sunlight',
    'food-lunch-by-water': 'Lunch and a cold drink on a ledge by the water',
    'bedroom-sunlit-linen': 'A sunlit bedroom with white linen and a wooden floor',
    'nightstand-honey-wood': 'A honey-toned wooden nightstand beside a made bed',
}

CAT_LABEL = {'exterior': 'Building', 'gardens': 'Gardens', 'pools': 'Pools', 'rooms': 'Rooms',
             'interiors': 'Interiors', 'conference': 'Meetings', 'dining': 'Dining', 'events': 'Events', 'people': 'People'}

# ---------------------------------------------------------------------------- images
IMAGES = {}   # key -> dict(path800, path1600, w, h, stock, cat)
def scan():
    for p in sorted((ROOT / 'assets/images/breez').glob('*/*-1600.webp')):
        key = p.name[:-10]
        if key in EXCLUDE: continue
        with Image.open(p) as im: w, h = im.size
        IMAGES[key] = dict(cat=p.parent.name, stock=False, w=w, h=h, rel=f'images/breez/{p.parent.name}/{key}')
    for p in sorted((ROOT / 'assets/images/stock').glob('*-1600.webp')):
        key = p.name[:-10]
        if key not in STOCK: continue
        with Image.open(p) as im: w, h = im.size
        IMAGES[key] = dict(cat='stock', stock=True, w=w, h=h, rel=f'images/stock/{key}')
USED = set()

def twins(keys):
    """Near-identical photographs (a few in the library are the same shot saved twice): key -> the key of its group.
    The living galleries treat a pair as one photograph, so the same picture never shows twice side by side."""
    import numpy as np
    sig = {}
    for k in keys:
        with Image.open(ROOT / 'assets' / (IMAGES[k]['rel'] + '-1600.webp')) as im:
            sig[k] = np.asarray(im.convert('L').resize((32, 24)), np.float32)
    group = {}
    for i, a in enumerate(keys):
        group.setdefault(a, a)
        for b in keys[i + 1:]:
            if b not in group and float(np.abs(sig[a] - sig[b]).mean()) < 2.0:
                group[b] = group[a]
    return group

def img(key, sizes='(max-width:760px) 100vw, 50vw', eager=False, alt=None):
    m = IMAGES[key]; USED.add(key)
    a = html.escape(alt if alt is not None else ALT.get(key, ''), quote=True)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    w1600 = 1600 if m['w'] >= 1600 else m['w']
    big = f', {m["rel"]}-2400.webp 2400w' if (ROOT / 'assets' / (m['rel'] + '-2400.webp')).exists() else ''
    return (f'<img src="{m["rel"]}-1600.webp" srcset="{m["rel"]}-800.webp 800w, {m["rel"]}-1600.webp {w1600}w{big}" '
            f'sizes="{sizes}" width="{m["w"]}" height="{m["h"]}" alt="{a}" {load} decoding="async">')

def ph(key, cls='', sizes='(max-width:760px) 100vw, 50vw', eager=False, cap=True, alt=None, extra=''):
    m = IMAGES[key]
    c = ''   # stock credits are kept on the photo-credits page and in docs/, not on the image
    return f'<figure class="ph {cls}"{extra}>{img(key, sizes, eager, alt)}{c}</figure>'


def hx(key, cls='', sizes='(max-width:760px) 100vw, 50vw', eager=False, alt=None, num=None, extra=''):
    n = f'<figcaption class="hx-no">{num}</figcaption>' if num else ''
    return f'<figure class="hx-ph {cls}"{extra}>{img(key, sizes, eager, alt)}{n}</figure>'

def crumb(label):
    return f'<nav class="crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><span>{label}</span></nav>'

# ---------------------------------------------------------------------------- chrome
ICON = {
  'phone': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2"/></svg>',
  'wa': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3Z"/></svg>',
  'cal': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="1"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>',
  'mail': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="1"/><path d="m3 7 9 6 9-6"/></svg>',
}
import hashlib as _hl
_SRC = {'site.css': 'src/css/site.css', 'heroes.css': 'src/css/heroes.css', 'motion.css': 'src/css/motion.css', 'site.js': 'src/js/site.js', 'effects.js': 'src/js/effects.js'}
# cache-busting: version each asset by its content, so every deploy that changes a file changes its URL
def _lf(p): return (ROOT / p).read_bytes().replace(b'\r\n', b'\n')   # identical output whether checked out with LF or CRLF
ASSET_V = {k: _hl.sha1(_lf(v)).hexdigest()[:10] for k, v in _SRC.items()}

NAV = [('rooms', 'Rooms'), ('pools', 'Pools'), ('dining', 'Dining'), ('meetings', 'Meetings & Events'),
       ('gallery', 'Gallery'), ('about', 'About'), ('contact', 'Contact')]

BODONI_TEXT = {'index': 'ThartofmakingyoufeelHome.'}   # Bodoni Moda is loaded as a subset of only these letters
PAGE_FONTS = {'meetings': 'family=Old+Standard+TT:ital,wght@0,400;0,700;1,400&family=Jost:wght@200;300;400;500&family=Mrs+Saint+Delafield',   # the editorial Meetings page
              'rooms': 'family=Inter+Tight:wght@300;400;500&family=Jost:wght@200;400;500'}   # the Rooms page: a plain grotesque, as in the Dev.UN reference
def href(slug): return 'index.html' if slug == 'index' else f'{slug}.html'
def cur(slug, s): return ' aria-current="page"' if slug == s else ''

def header(slug):
    MARK = MARK_HTML
    left = ''.join(f'<a href="{href(s)}"{cur(slug, s)}>{t}</a>' for s, t in NAV[:4])
    right = ''.join(f'<a href="{href(s)}"{cur(slug, s)}>{t}</a>' for s, t in NAV[4:])
    ov = ''.join(f'<li><a href="{href(s)}"{cur(slug, s)}>{t}</a></li>' for s, t in [('index', 'Home')] + NAV + [('faq', 'Questions'), ('book', 'Book a stay')])
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="hdr{' hdr--over' if slug in ('index', 'meetings', 'rooms') else ''}">
  <div class="hdr-in">
    <nav class="nav" aria-label="Primary">{left}</nav>
    {MARK}
    <nav class="nav nav--r" aria-label="Secondary">{right}<a class="btn btn--book" href="book.html"{cur(slug, 'book')}>Book now</a></nav>
    <a class="btn btn--book hdr-book" href="book.html">Book now</a>
    <button class="menu-btn" type="button" data-open-menu aria-controls="menu" aria-expanded="false"><i></i>Menu</button>
  </div>
</header>
<div class="overlay" id="menu" aria-hidden="true" role="dialog" aria-modal="true" aria-label="Menu">
  <div class="ov-top">{MARK}<button class="ov-close" type="button">Close</button></div>
  <ul class="ov-nav">{ov}</ul>
  <div class="ov-foot"><a class="btn btn--book" href="book.html">{ICON['cal']} Book now</a><a class="btn btn--wa" href="{WA}" target="_blank" rel="noopener">{ICON['wa']} WhatsApp {PHONE_DISPLAY}</a><a class="btn btn--light" href="{TEL}">{ICON['phone']} Call reception</a></div>
</div>'''

MARK_HTML = ('<a class="mark" href="index.html" aria-label="The Breez Hotel · Busia, home">' + BM.pavilion('mark-emb') +
             '<span class="mark-txt">' + BM.wordmark('mark-word') + '<span>Hotel · Busia</span></span></a>')

def footer():
    g1 = [('index', 'Home'), ('about', 'About'), ('rooms', 'Rooms'), ('pools', 'Pools'), ('dining', 'Dining')]
    g2 = [('meetings', 'Meetings &amp; Events'), ('gallery', 'Gallery'), ('contact', 'Contact'), ('faq', 'Questions'), ('book', 'Book a stay')]
    ul = lambda g: ''.join(f'<li><a href="{href(s)}">{t}</a></li>' for s, t in g)
    return f'''<footer class="ftr">
  <svg class="ftr-edge" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 120V78L330 104L640 40L800 82L1010 58L1440 96V120Z"/></svg>
  <div class="wrap ftr-body">
    <div class="ftr-grid">
      <div class="ftr-brand"><a class="ftr-mark" href="index.html" aria-label="The Breez Hotel · Busia, home"><b>The Breez</b> <span>Hotel &middot; Busia</span></a><p>Karibu. We look forward to welcoming you.</p></div>
      <nav class="ftr-nav" aria-label="Footer"><span class="label">Explore</span><ul>{ul(g1)}</ul></nav>
      <nav class="ftr-nav" aria-label="Footer, more"><span class="label">&nbsp;</span><ul>{ul(g2)}</ul></nav>
      <div class="ftr-contact"><span class="label">Contact</span><ul><li><a href="{TEL}">{PHONE_DISPLAY}</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li>{ADDRESS}</li></ul>
        <div class="ftr-social"><a href="{FB}" target="_blank" rel="noopener" aria-label="The Breez Hotel on Facebook">{SOCIAL_ICON['fb']}</a><a href="{TT}" target="_blank" rel="noopener" aria-label="The Breez Hotel on TikTok">{SOCIAL_ICON['tt']}</a><a href="{WA}" target="_blank" rel="noopener" aria-label="WhatsApp reception">{ICON['wa']}</a></div></div>
    </div>
    <div class="ftr-base"><span>&copy; <span data-year>2026</span> The Breez Hotel, Busia, Kenya</span><span><a href="credits.html">Photo credits</a> &middot; Bookings are requests until confirmed by the hotel.</span><a class="ftr-top" href="#main">Back to top <span aria-hidden="true">&uarr;</span></a></div>
  </div>
</footer>
<nav class="dock" aria-label="Quick actions"><a href="{TEL}">{ICON['phone']} Call</a><a href="{WA}" target="_blank" rel="noopener">{ICON['wa']} WhatsApp</a><a href="book.html">{ICON['cal']} Book</a></nav>'''

def jsonld():
    d = {"@context": "https://schema.org", "@type": "Hotel", "name": "The Breez Hotel", "url": BASE_URL,
         "image": BASE_URL + "images/og-image.jpg", "telephone": "+254707461665", "email": EMAIL,
         "address": {"@type": "PostalAddress", "streetAddress": "Kisumu–Busia Road", "addressLocality": "Busia", "addressCountry": "KE"},
         "sameAs": [FB, TT],
         "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True} for n in
                            ["Swimming pools", "Kids' pool", "Restaurant", "Bar", "Meeting rooms", "Free Wi-Fi", "Secure parking", "Gardens"]]}
    return f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>'

NEXT = {
    'index': ('Plan your visit', 'Stay, swim, dine or gather at <em>The Breez.</em>',
              [('book.html', 'Book your stay', 'btn--book', ''), ('meetings.html#enquire', 'Plan your event', 'btn--ghost', ''),
               (wa('Hello The Breez Hotel, I would like to ask about a stay.'), 'WhatsApp the hotel', 'btn--wa', 'wa')]),
    'dining': ('Dining at The Breez', 'Hungry, or <em>planning ahead?</em>',
               [(wa('Hello The Breez Hotel, I would like to ask about the restaurant.'), 'Make an enquiry', 'btn--wa', 'wa'),
                ('book.html', 'Book your stay', 'btn--book', ''), ('{TEL}', 'Call the hotel', 'btn--ghost', 'phone')]),
    'gallery': ('Seen enough?', 'Come and see it <em>for yourself.</em>',
                [('book.html', 'Book your stay', 'btn--book', ''), ('meetings.html#enquire', 'Plan your event', 'btn--ghost', ''),
                 ('contact.html', 'Contact the hotel', 'btn--ghost', '')]),
}

def next_band(slug):
    if slug not in NEXT: return ''
    k, h, acts = NEXT[slug]
    btns = ''.join(f'<a class="btn {c}" href="{u.replace("{TEL}", TEL)}"{" target=\"_blank\" rel=\"noopener\"" if u.startswith("https://wa.me") else ""}>{ICON[i] if i else ""}{l}</a>' for u, l, c, i in acts)
    return f'<section class="nx" aria-label="Next step"><div class="nx-in"><div><p class="nx-k">{k}</p><h2 class="nx-h">{h}</h2></div><div class="nx-acts">{btns}</div></div></section>'

import re as _re
# Meetings: large photographs drift gently with scroll ([data-pan], shared with the homepage); accents drift the other way
ME_PAN = {'me-gd-main': '0.04', 'me-wed-main': '0.05', 'me-pano': '0.05', 'me-out-bg': '0.06', 'me-cat-a': '0.05', 'me-close-bg': '0.06',
          'me-gd-arch': '-0.03', 'me-wed-side': '-0.04', 'me-cat-b': '-0.04'}
def meetings_motion(doc):
    """Meetings below the opening uses one entrance system (effects.js, "Meetings, below the opening"), so the older
    per-element reveals are taken off here, and its large photographs are marked for the gentle scroll drift."""
    a = doc.index('<main'); b = doc.index('</main>')
    m = doc[a:b]
    h = m.index('</section>') + len('</section>')          # the opening keeps its own choreography
    rest = _re.sub(r'\s+data-(?:reveal|split|stagger)="[^"]*"', '', m[h:])
    rest = _re.sub(r'\s+data-stagger(?=[\s>])', '', rest)
    rest = _re.sub(r'class="([^"]*)"', lambda k: 'class="%s"' % ' '.join(c for c in k.group(1).split() if c != 'rv'), rest)
    def pan(k):
        f = next((ME_PAN[c] for c in k.group(1).split() if c in ME_PAN), None)
        return k.group(0) if f is None or 'data-pan' in k.group(0) else k.group(0)[:-1] + f' data-pan="{f}">'
    rest = _re.sub(r'<figure class="([^"]*)"[^>]*>', pan, rest)
    return doc[:a] + m[:h] + rest + doc[b:]

PRIVACY = 'Your details are used only to answer this request.'

# Hidden from people and assistive technology; bots that fill every field are turned away by the endpoint.
HONEYPOT = '<div class="hp" aria-hidden="true"><label>Leave this empty<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>'

def page(slug, title, desc, body, og_img='images/og-image.jpg'):
    url = BASE_URL + ('' if slug == 'index' else f'{slug}.html')
    full = title if slug == 'index' else f'{title} · The Breez Hotel, Busia'
    BASE_TAG = f'\n<base href="{SERVE_PATH}">' if slug == '404' else ''
    if TARGET == 'cpanel':   # staging: not indexed; the email option posts to the PHP endpoint (src/api/enquiry.php)
        BASE_TAG += f'\n<meta name="robots" content="noindex, nofollow">\n<meta name="breez-api" content="{SERVE_PATH}api/enquiry.php">'
    ld = jsonld() if slug in ('index', 'contact') else faq_jsonld() if slug == 'faq' else ''
    doc = f'''<!DOCTYPE html>
<html lang="en-KE">
<head>
<meta charset="utf-8">{BASE_TAG}
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(full)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#20392B">
<meta property="og:type" content="website"><meta property="og:site_name" content="The Breez Hotel">
<meta property="og:title" content="{html.escape(full, quote=True)}"><meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE_URL}{og_img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:locale" content="en_KE"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="images/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400;1,500&family=Karla:wght@400;500;700&display=swap">
{'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400;1,6..96,400&display=swap&amp;text=' + BODONI_TEXT[slug] + '">' if slug in BODONI_TEXT else ''}
{'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?' + PAGE_FONTS[slug] + '&amp;display=swap">' if slug in PAGE_FONTS else ''}
<link rel="stylesheet" href="assets/site.css?v={ASSET_V["site.css"]}">
<link rel="stylesheet" href="assets/heroes.css?v={ASSET_V["heroes.css"]}">
<link rel="stylesheet" href="assets/motion.css?v={ASSET_V["motion.css"]}">
{ld}
</head>
<body class="p-{slug}">
{notice()}
{header(slug)}
<main id="main">
{body}
{next_band(slug)}
</main>
{footer()}
<script src="assets/site.js?v={ASSET_V["site.js"]}" defer></script>
<script src="assets/effects.js?v={ASSET_V["effects.js"]}" defer></script>
</body>
</html>
'''
    if slug == 'meetings': doc = meetings_motion(doc)
    doc = doc.replace(' novalidate>', ' novalidate>' + HONEYPOT)
    (OUT / href(slug)).write_text(doc, encoding='utf-8')

def notice():
    """A one-line hotel notice above the header (dashboard: Website content), only when approved."""
    n = CONTENT.get('site', {}).get('notice', {})
    if not shown(n): return ''
    link = n.get('link') or ''
    return (f'<p class="notice" role="note"><span data-c="site.notice" data-fb="">{html.escape(n["value"])}</span>'
            + (f' <a href="{html.escape(link, quote=True)}">{html.escape(n.get("link_label") or "Find out more")}</a>' if link else '') + '</p>')

def head(label, title, extra='', light=False, tag='h2'):
    return f'<div class="head{" head--light" if light else ""} rv"><div><span class="label{" label--light" if light else ""}">{label}</span><{tag} class="h-l">{title}</{tag}></div><div>{extra}</div></div>'

# ---------------------------------------------------------------------------- pages
# content/site.json is the single source for hotel facts, rooms, rates and policies (edited in the dashboard, /manage/).
# A value reaches the public site only when its status is confirmed, approved or listed; proposals stay in the dashboard.
CONTENT = json.loads((ROOT / 'content/site.json').read_text(encoding='utf-8'))
SHOWN = {'confirmed', 'approved', 'listed'}
_TODAY = datetime.date.today().isoformat()
def shown(f):
    """A value goes on the public site when the hotel has confirmed or approved it (or platforms list it), and, if it
    carries effective dates (prices), only from 'from' until 'to' inclusive. The build runs on each publish."""
    return (isinstance(f, dict) and f.get('status') in SHOWN and f.get('value') not in (None, '')
            and (f.get('from') or '') <= _TODAY and (not f.get('to') or _TODAY <= f['to']))
def kes(n): return 'Included' if n == 0 else f'KES {n:,}'
def fact(path, f, fallback='', fmt=''):
    """A content value as a span the dashboard preview can update (site.js, data-c). Hidden values show the fallback."""
    v = f.get('value') if shown(f) else None
    t = fallback if v is None else (kes(v) if fmt == 'kes' else str(v))
    return (f'<span data-c="{path}"{f" data-fmt={chr(34)}{fmt}{chr(34)}" if fmt else ""} data-fb="{html.escape(fallback, quote=True)}">'
            f'{html.escape(t)}</span>')
def ask(q, label='Ask on WhatsApp', cls='ask'):
    return f'<a class="{cls}" href="{wa("Hello, The Breez. " + q)}" target="_blank" rel="noopener">{label}</a>'
def item(group, iid):
    """One entry of a content list (policies, pools, dining.hours) by id."""
    return next(x for x in group if x['id'] == iid)
def P(iid): return item(CONTENT['pools'], iid)
def POL(iid): return item(CONTENT['policies'], iid)
def DH(iid): return item(CONTENT['dining']['hours'], iid)
def told(path, p, label='Ask on WhatsApp'):
    """A fact when it may be shown, otherwise a one-tap WhatsApp question that already holds the guest's question."""
    return fact(path, p, '') + ('' if shown(p) else ask(p['ask'], label))
def subnav(items, label='On this page'):
    """A slim index of a page's sections, held under the header (the Rooms index, for any page)."""
    lis = ''.join(f'<li><a href="{h}"{_ext(h)}>{t}</a></li>' for h, t in items)
    return f'<nav class="pn" aria-label="{label}"><ol>{lis}</ol></nav>'
def _ext(h): return ' target="_blank" rel="noopener"' if h.startswith('http') else ''
def pathways(hid, kicker, title, items, tone=''):
    """'Where next': the useful next steps from a page as a numbered editorial list on thin rules (no cards)."""
    lis = ''.join(f'<li><a href="{h}"{_ext(h)}><span class="pw-n">{i:02d}</span><span class="pw-t">{t}</span>'
                  f'<span class="pw-d">{d}</span><span class="pw-a" aria-hidden="true">&rarr;</span></a></li>' for i, (h, t, d) in enumerate(items, 1))
    return (f'<section class="pw{" pw--" + tone if tone else ""}" aria-labelledby="{hid}"><div class="wrap"><div class="pw-head"><span class="label">{kicker}</span>'
            f'<h2 class="pw-h" id="{hid}">{title}</h2></div><ol class="pw-l">{lis}</ol></div></section>')
R = sorted((r for r in CONTENT['rooms'] if r.get('published')), key=lambda r: r['order'])
RID = {r['id']: r for r in R}
ROOM_ORDER = tuple(r['id'] for r in R)
def _guests(n): return f'{n} guest{"s" if n != 1 else ""}'
ROOMS = {r['id']: {'Room': r['name'], 'Bed': r['bed']['value'], 'Sleeps': _guests(r['sleeps']['value']),
                   'Balcony': 'Listed' if shown(r['balcony']) else 'Not listed',
                   'Air conditioning': 'Listed' if shown(r['climate']) else 'Not listed',
                   'View': r['view']['value'], 'Breakfast': 'Included as listed' if shown(r['breakfast']) else 'Ask', 'Rate': 'On request'}
         for r in R}

STORY = [
    ('entrance-gate', 'Arrive', 'Through the gate.', 'The stone sign says Karibu. Secure parking waits inside.', 'contact.html', 'Find us', 'stone'),
    ('room-four-poster-window', 'Stay', 'A room by the garden.', 'Single, Double, Deluxe and King rooms, with Wi-Fi and housekeeping.', 'rooms.html', 'See the rooms', 'warm'),
    ('pool-umbrellas-above', 'Swim', 'Two pools in the palm court.', 'A main pool, a kids’ pool, loungers and shade.', 'pools.html', 'Visit the pools', 'pool'),
    ('poolside-meal-juice', 'Dine', 'Lunch at the water’s edge.', 'Restaurant, bar and poolside service. Breakfast with stays, as listed.', 'dining.html', 'Restaurant &amp; bar', 'warm'),
    ('courtyard-fountain-gazebos', 'Celebrate', 'Evenings on the lawn.', 'Gazebos, a fountain and marquees for weddings, ruracio and parties.', 'meetings.html', 'Plan an event', 'green'),
]
STORY_IMGS = [x[0] for x in STORY]


MOOD_POS = {'gazebo-cypress': '45% 50%', 'pool-terrace-kids-pool': '58% 60%', 'garden-party-setup': '50% 60%', 'room-four-poster-window': '55% 50%'}

MOOD_LAYOUT = {  # main photo, supporting photo, composition
    '01': ('garden-gazebo-roof', None, 'square'),
    '02': ('pool-umbrellas-above', 'pool-lanes-2', 'wide'),
    '03': ('tent-wedding-setup', 'garden-party-setup', 'tall'),
    '04': ('room-four-poster-2', None, 'portrait'),
}
PAN = {'square': '0.05', 'wide': '0.07', 'tall': '0.06', 'portrait': '0.05'}
PLACE_WORDS = ['unwind', 'gather', 'celebrate', 'discover', 'belong']

MOODS = [
    ('01', 'The quiet of morning', 'Let the day begin <em>gently</em>.', 'gazebo-cypress',
     'Early light on the lawns, the gazebos still in shade, and breakfast with your stay where the room rate includes it.',
     'dining.html', 'Discover dining', 'wide'),
    ('02', 'The brightness of afternoon', 'Where the afternoon <em>slows down</em>.', 'pool-terrace-kids-pool',
     'Sun on the water, shade under the blue umbrellas, a lounger by the pool and a fresh juice brought to the table.',
     'pools.html', 'Discover the pools', 'tall'),
    ('03', 'The art of coming together', 'Good moments are <em>better shared</em>.', 'garden-party-setup',
     'Round tables on the lawn, a marquee for the wedding, a hall set for the workshop. There is room for everyone who matters.',
     'meetings.html', 'Discover meetings &amp; celebrations', 'cine'),
    ('04', 'The beauty of evening', 'As the day settles, <em>stay a little longer</em>.', 'room-four-poster-window',
     'The garden goes quiet, the lights come on along the veranda, and a four-poster bed with fresh linen is waiting.',
     'rooms.html', 'Discover the rooms', 'side'),
]

HIGHLIGHTS = [  # short lines for the botanical band: each is the opening of the confirmed copy
    ('leaf', '01', 'A place to unwind', 'Palms, lawns, gazebos and a fountain in the courtyard.', 'about.html', 'The hotel and its grounds'),
    ('wave', '02', 'Moments by the pool', 'A swimming pool and a children&rsquo;s pool, with loungers and blue umbrellas.', 'pools.html', 'See the pools'),
    ('star', '03', 'Room to come together', 'Halls, lawns and marquees for conferences, weddings, ruracio and birthdays.', 'meetings.html', 'Plan an event'),
    ('bed', '04', 'A stay to remember', 'Four room categories, with free Wi-Fi, daily housekeeping and secure parking.', 'rooms.html', 'See the rooms'),
]
LEAVES = 'images/botanical/leaves'
LOWER_ICONS = {'leaf': '<path d="M20.5 3.5C11 3.6 4.6 8.4 4.2 15.6c-.1 1.2 0 2.4.4 3.5L2.8 21l1.4 1.4 1.9-1.9c1 .4 2.2.5 3.4.4 7.2-.5 11-6.9 11-17.4zM8.9 18.1l6.7-6.7-1.4-1.4-6.7 6.7c-.2-.7-.2-1.4-.1-2.1.3-4.9 4.3-8.4 10.8-8.9-.5 6.5-3.6 11-8.6 11.4-.3 0-.5 0-.7 0z"/>',
    'bed': '<path d="M3 5h2.6v6.2H8V9.4C8 8.1 9 7 10.4 7h7.8C20.3 7 22 8.7 22 10.8V19h-2.6v-2.6H5.6V19H3zm2.6 8.8h13.8v-2.6H5.6z"/>'}
SOCIAL_ICON = {
    'fb': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 21v-7.6h2.6l.4-3h-3V8.5c0-.9.3-1.5 1.5-1.5h1.6V4.3c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H7.8v3h2.6V21z"/></svg>',
    'tt': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.6 3c.3 2.2 1.6 3.6 3.9 3.8v2.6c-1.4.1-2.6-.3-3.9-1.1v5.6c0 6.9-7.6 9.1-10.6 4.1-2-3.2-.8-8.9 5.6-9.1v2.7c-.5.1-1 .2-1.5.4-1.4.5-2.2 1.4-2 3 .4 3.1 6 4 5.6-2V3z"/></svg>',
}

def lower_home():
    hl = ''.join(
        f'<li class="bt-f rv"><svg class="bt-i" viewBox="0 0 24 24" aria-hidden="true">{({**EXP_ICONS, **LOWER_ICONS})[ic]}</svg>'
        f'<span class="bt-no">{n}</span><h3>{h}</h3><p>{t}</p><a class="bt-a" href="{u}">{lt}</a></li>' for ic, n, h, t, u, lt in HIGHLIGHTS)
    return f'''<section class="lw-rev" aria-labelledby="rev-h">
  <div class="lw-rev-ph" data-pan="0.06">{img('linen-coffee-eucalyptus', '100vw')}</div>
  <div class="lw-rev-in wrap">
    <div class="lw-rev-panel rv">
      <span class="ed-kick">Guest reviews</span>
      <h2 id="rev-h">What our guests say</h2>
      <p>The best way to know a place is to hear it from the people who stayed. Guests share their time at The Breez in their own words on Google and on Facebook.</p>
      <div class="lw-rev-links"><a class="ed-mood-link" href="{MAP_PLACE}" target="_blank" rel="noopener">Read reviews on Google<span aria-hidden="true"> &rarr;</span></a><a class="ed-mood-link" href="{FB}" target="_blank" rel="noopener">Visit us on Facebook<span aria-hidden="true"> &rarr;</span></a></div>
    </div>
    <div class="lw-book rv">
      <p class="lw-book-line">Karibu. <em>Your room is waiting.</em></p>
      <div class="lw-book-act"><a class="hb-btn hb-btn--gold" href="book.html">Book your stay</a><a class="lw-wa" href="{WA}" target="_blank" rel="noopener">or ask us on WhatsApp</a></div>
    </div>
  </div>
</section>

<section class="lw-hl" aria-labelledby="hl-h">
  <div class="bt-band">
    <picture class="bt-leaves" aria-hidden="true">
      <source media="(max-width:1179px)" srcset="{LEAVES}-corner-320.webp 320w, {LEAVES}-corner-640.webp 640w" sizes="(max-width:760px) 66vw, 340px" width="640" height="400">
      <img src="{LEAVES}-side-380.webp" srcset="{LEAVES}-side-380.webp 380w, {LEAVES}-side-760.webp 760w" sizes="390px" width="760" height="1000" alt="" loading="lazy" decoding="async">
    </picture>
    <div class="bt-in">
      <div class="bt-intro rv">
        <span class="bt-k">Why guests choose us</span>
        <h2 class="bt-h" id="hl-h">Rooted in the <em>garden</em>.</h2>
        <p class="bt-p">From the rooms to the pool, life at The Breez opens onto the garden.</p>
      </div>
      <ul class="bt-list" role="list">{hl}</ul>
    </div>
  </div>
</section>

<section class="lw-loc" aria-labelledby="loc-h">
  <div class="wrap lw-loc-grid">
    <div class="lw-loc-text">
      <span class="ed-kick rv">Find us</span>
      <h2 class="lw-loc-title rv" id="loc-h">We are <em>here.</em></h2>
      <p class="lw-loc-line rv">A little place to find your own moment.</p>
      <p class="lw-loc-intro rv">On the Kisumu&ndash;Busia Road in Busia, western Kenya, close to the Uganda border, with secure parking on site.</p>
      <dl class="lw-loc-dl rv">
        <div><dt>Address</dt><dd>{ADDRESS}</dd></div>
        <div><dt>Call</dt><dd><a href="{TEL}">{PHONE_DISPLAY}</a></dd></div>
        <div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
      </dl>
      <div class="lw-loc-links rv"><a class="ed-mood-link" href="{MAP_PLACE}" target="_blank" rel="noopener">Open in Google Maps<span aria-hidden="true"> &rarr;</span></a><a class="ed-mood-link" href="contact.html">Directions and contact<span aria-hidden="true"> &rarr;</span></a></div>
    </div>
    <div class="lw-map rv" data-map>
      <iframe src="{MAP_EMBED}" title="Map showing The Breez Hotel on the Kisumu&ndash;Busia Road, Busia" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
      <div class="lw-pin" aria-hidden="true"><span class="lw-pin-label">The Breez Hotel</span><svg viewBox="0 0 24 32"><path d="M12 0C5.4 0 0 5.2 0 11.7 0 20.4 12 32 12 32s12-11.6 12-20.3C24 5.2 18.6 0 12 0z"/><circle cx="12" cy="11.5" r="4.3"/></svg></div>
      <span class="lw-map-coord" aria-hidden="true">0.4565&deg; N &middot; 34.1216&deg; E</span>
    </div>
  </div>
</section>'''

def signature_sec():
    """The Breez signature: the script crosses from a plum band into the hotel's own photographs."""
    return f'''<section class="sg" data-sig aria-labelledby="sg-h">
  <div class="sg-band" aria-hidden="true"></div>
  <div class="sg-in">
    <p class="sg-k">The Breez &middot; Busia, Kenya</p>
    <h2 class="sr-only" id="sg-h">The Breez</h2>
    <p class="sg-line">Palms, pools and a garden of gazebos on the Kisumu&ndash;Busia Road.</p>
    <figure class="sg-ph sg-a" data-pan="0.05">{img('building-palms-pool-court', '(max-width:760px) 100vw, 50vw')}</figure>
    <figure class="sg-ph sg-b">{img('entrance-lobby', '(max-width:760px) 50vw, 24vw')}</figure>
    <figure class="sg-ph sg-c">{img('pool-top-down', '(max-width:760px) 40vw, 12vw')}</figure>
    <div class="sg-word">{BM.signature()}</div>
  </div>
</section>'''

def editorial():
    # The welcome, after the LEKTOV Boutique Hotel reference by Natalia Tugova (design-references/homepage/
    # discover-primary-reference.png): an ivory panel inside a deep frame; a small photograph at the upper left,
    # the words and a bracketed link beside it, a very large three-line capital heading at the lower left with
    # an italic middle line and the address under it; a tall photograph filling the right.
    karibu = f'''<section class="dv" aria-labelledby="dv-h">
  <div class="dv-panel">
    <figure class="dv-small" data-reveal="up">{img('sign-the-breeze-hotel-karibu', '(max-width:760px) 40vw, 14vw')}</figure>
    <div class="dv-words rv">
      <p>In Swahili, <em>karibu</em> is a welcome and an invitation to come closer. At The Breez it begins at the gate and carries on along the shaded veranda, past the fountain and the gazebos, to a cool drink by the pool and a quiet room at the end of the day.</p>
      <a class="dv-go" href="about.html" aria-label="Discover the hotel and its grounds">(Discover)</a>
    </div>
    <h2 class="dv-h" id="dv-h"><span>Karibu,</span> <em>come</em> <span>closer</span></h2>
    <p class="dv-addr">Kisumu&ndash;Busia Road,<br>Busia, Kenya</p>
    <a class="dv-tall" href="about.html" tabindex="-1" aria-hidden="true">{img('entrance-lobby', '(max-width:760px) 100vw, 44vw')}</a>
  </div>
</section>'''
    def strip(h):
        return h.replace('<em>', '').replace('</em>', '').rstrip('.')
    M = {m[0]: m for m in MOODS}
    def tile(cls, key, title, line, desc, url, sizes='(max-width:900px) 100vw, 26vw'):
        return (f'<a class="mm-t mm-t--{cls}" href="{url}" aria-label="{title}. {line}. {desc}"><figure class="mm-ph">{img(key, sizes)}</figure>'
                f'<span class="mm-cap" aria-hidden="true"><span class="mm-cap-t">{title}</span> <span class="mm-cap-l">{line}</span></span></a>')
    n1, n2, n3, n4 = M['01'], M['02'], M['03'], M['04']
    tiles = ''.join([
        tile('pair', 'garden-gazebo-roof', n1[1], strip(n1[2]), n1[4], n1[5]),
        tile('pair', 'pool-umbrellas-above', n2[1], strip(n2[2]), n2[4], n2[5]),
        tile('wide', 'hall-banquet-gold', n3[1], strip(n3[2]), n3[4], n3[5], '(max-width:900px) 100vw, 54vw'),
        tile('tall', 'tent-wedding-setup', 'A marquee for the wedding', 'Round tables on the lawn', 'There is room for everyone who matters.', n3[5]),
        tile('tall', 'room-four-poster-2', n4[1], strip(n4[2]), n4[4], n4[5]),
    ])
    links = ''.join(f'<li><a href="{m[5]}"><span>{m[1]}</span><i aria-hidden="true">&rarr;</i></a></li>' for m in MOODS)
    words = ''.join(('<span class="on">' if i == 0 else '<span>') + ''.join(f'<b style="--i:{j}">{c}</b>' for j, c in enumerate(w)) + '</span>' for i, w in enumerate(PLACE_WORDS))
    story_sec = f'''<section class="mm" data-mm aria-labelledby="moods-h">
  <div class="mm-stage">
  <div class="mm-band">
    <div class="mm-band-in">
      <div class="mm-text">
        <span class="mm-k">The Breez experience</span>
        <h2 class="mm-h" id="moods-h"><span>The many moods</span><em>of The Breez</em></h2>
        <p class="mm-lead">The best time to visit? Every hour of the day.</p>
        <p class="mm-p">Some places are made for slowing down. At The Breez, discover the pleasure of peaceful mornings, refreshing afternoons, meaningful gatherings and evenings worth remembering.</p>
      </div>
    </div>
  </div>
  <div class="mm-cols">{tiles}</div>
  </div>
</section>'''

    return karibu + '\n' + story_sec

EXP_SPANS = [5, 3, 4, 3, 4, 5, 4, 5, 3, 5, 3, 4]          # 12-column mosaic rhythm (rows 5-3-4, 3-4-5, 4-5-3, 5-3-4), used by the gallery archive
EXP_ICONS = {
    'pin': '<path d="M12 2a7 7 0 0 0-7 7c0 5.3 7 13 7 13s7-7.7 7-13a7 7 0 0 0-7-7zm0 9.6A2.6 2.6 0 1 1 12 6.4a2.6 2.6 0 0 1 0 5.2z"/>',
    'wave': '<path d="M1 7.6c2 0 3-1.6 5.5-1.6S9.8 7.6 12 7.6 15 6 17.5 6 21 7.6 23 7.6v3c-2 0-3-1.6-5.5-1.6S14.2 10.6 12 10.6 9 9 6.5 9 3 10.6 1 10.6zm0 6.4c2 0 3-1.6 5.5-1.6s3.3 1.6 5.5 1.6 3-1.6 5.5-1.6S21 14 23 14v3c-2 0-3-1.6-5.5-1.6S14.2 17 12 17s-3-1.6-5.5-1.6S3 17 1 17z"/>',
    'cup': '<path d="M3 8h14v5a6 6 0 0 1-6 6H9a6 6 0 0 1-6-6zm14 1.5h1.5a3 3 0 0 1 0 6H17v-2.4h1.5a.6.6 0 0 0 0-1.2H17zM2 20.5h17V23H2zM7 1.5c1 1 1 2.2 0 3.3s-1 2 0 2.7H5c-1-1-1-2 0-3s1-2 0-3zm4.5 0c1 1 1 2.2 0 3.3s-1 2 0 2.7h-2c-1-1-1-2 0-3s1-2 0-3z"/>',
    'star': '<path d="M12 1.8l3.1 6.6 7.2.9-5.3 5 1.4 7.1L12 17.9l-6.4 3.5L7 14.3l-5.3-5 7.2-.9z"/>',
}
def home():
    stay = f'''<section class="sec" aria-labelledby="stay-h">
  <div class="wrap">
    {head('01 · Stay', '<span id="stay-h">Rooms that open onto the garden and the pool</span>', '<p class="lead">Four room categories, from a single for the solo traveller to a King room for two. Every stay includes Wi-Fi, housekeeping and secure parking.</p>')}
    <div class="stay-spread">
      <a class="stay-card sc1 rv" href="rooms.html#double">{ph('room-four-poster-window', 'ph--zoom', '(max-width:760px) 100vw, 40vw')}<span class="meta">Double · King</span><h3>Four-poster calm</h3><p>Rooms with a four-poster bed, desk and en-suite bathroom.</p></a>
      <a class="stay-card sc2 rv" href="rooms.html#deluxe">{ph('room-grey-bedding', 'ph--zoom', '(max-width:760px) 100vw, 50vw')}<span class="meta">Deluxe</span><h3>Room to settle in</h3><p>Air conditioning, as listed for this category.</p></a>
      <div class="stay-cta rv"><p class="lead">Rates depend on dates and room. Send a request and reception replies with availability.</p><div class="btn-row"><a class="btn btn--solid" href="rooms.html">See the rooms</a><a class="btn" href="book.html">Request a booking</a></div></div>
      <a class="stay-card sc3 rv" href="rooms.html#single">{ph('bed-detail', 'ph--zoom', '30vw')}<span class="meta">Standard Single</span><h3>For one</h3></a>
    </div>
  </div>
</section>'''
    return f'''<section class="hx-home hb" aria-label="Welcome to The Breez Hotel">
  {hx('pool-loungers', 'hb-ph', '100vw', eager=True).replace('<figure ', '<figure data-hero-pan ', 1)}
  <div class="hb-in hs">
    <h1 class="hs-h"><span class="hs-k"><span class="hs-orn">{BM.pavilion('hs-emb')}</span><span class="hs-w">The art of</span></span>
      <span class="hs-m"><span class="hs-l"><span>making</span></span> <span class="hs-l hs-l2"><span>you feel</span></span></span>
      <span class="hs-a"><span class="hs-ai">at home</span><span class="hs-dot">.</span></span><span class="sr-only"> &mdash; The Breez Hotel, Busia</span></h1>
    <div class="hs-actions"><a class="hb-btn hb-btn--gold" href="book.html">Book your stay</a><a class="hs-link" href="about.html">Explore the hotel <span aria-hidden="true">&rarr;</span></a></div>
  </div>
</section>

{signature_sec()}

{editorial()}

{pathways('plan-h', 'Plan your visit', 'Where would you like <em>to begin?</em>', [
    ('rooms.html', 'Rooms', 'Four kinds of room, side by side'),
    ('rooms.html#compare', 'Rates and comparison', 'What each room offers, and how to get a rate'),
    ('dining.html', 'Dining', 'Breakfast, the restaurant and the bar'),
    ('pools.html', 'Pools', 'The main pool and the kids&rsquo; pool'),
    ('meetings.html', 'Meetings and events', 'Halls, lawns, weddings and birthdays'),
    ('gallery.html', 'Gallery', 'Every photograph of the hotel'),
    ('contact.html#directions', 'Find the hotel', 'Kisumu&ndash;Busia Road, Busia'),
    (wa('Hello, The Breez. I have a question about a stay.'), 'Ask a question', 'Reception answers on WhatsApp'),
    ('book.html', 'Book a stay', 'Send your dates; reception confirms'),
])}

{lower_home()}'''

def about():
    """About, after the Soléa reference (design-references/about-us/about-us-primary-reference.png): a full-bleed
    photograph with the headline set to the right; an ivory band with the story beside three linked photographs;
    a dark band with the welcome, a short numbered list and a photograph to the edge; the stay, with a heading,
    actions and a four-photograph cluster; and the closing photograph band for events. Facts from the 2021
    brochure only where the site already confirms them."""
    def card(href_, key, t, s):
        return (f'<li><a class="au-card" href="{href_}"><figure>{img(key, "(max-width:760px) 50vw, 22vw")}</figure>'
                f'<span class="au-card-t">{t}</span><span class="au-card-s">{s}</span><span class="au-card-go" aria-hidden="true">&rarr;</span></a></li>')
    return f"""<section class="au-hero" aria-labelledby="au-h1">
  <figure class="au-hero-ph">{img('building-palms-pool-court', '100vw', eager=True)}</figure>
  <div class="au-hero-shade" aria-hidden="true"></div>
  <div class="au-hero-in">
    <div class="au-crumb">{crumb('About')}</div>
    <div class="au-hero-copy">
      <p class="au-k au-k--light">About The Breez &middot; Busia, Kenya</p>
      <h1 class="au-h1" id="au-h1">More than a place <em>to stay.</em></h1>
      <p class="au-hero-sub">A welcoming hotel in Busia, where relaxation, hospitality and memorable moments come together.</p>
      <div class="au-hero-acts"><a class="btn btn--book" href="book.html">{ICON['cal']} Book a room</a><a class="au-link au-link--light" href="#story">Discover The Breez</a></div>
    </div>
  </div>
</section>

<section class="au-story" id="story" aria-labelledby="story-h">
  <div class="au-story-txt rv">
    <p class="au-k">Our story</p>
    <h2 class="au-h" id="story-h">A garden hotel <em>in Busia town.</em></h2>
    <p>The Breez stands on the Kisumu&ndash;Busia Road, in a calm, residential part of Busia town and within easy reach of the Uganda border. Behind the carved Karibu gate are guest rooms, a main pool and a kids&rsquo; pool, a restaurant and pool bar, meeting and banquet halls, and lawns with gazebos and a fountain.</p>
    <a class="au-link" href="gallery.html">See the hotel in pictures</a>
  </div>
  <ul class="au-cards" aria-label="Explore the hotel">
    {card('rooms.html', 'room-four-poster-window', 'Guest rooms', 'Single, Double, Deluxe and King')}
    {card('pools.html', 'pool-umbrellas-above', 'Two pools', 'The main pool and the kids&rsquo; pool')}
    {card('dining.html', 'poolside-meal-juice', 'Restaurant &amp; bar', 'Meals indoors and by the pool')}
  </ul>
</section>

<section class="au-wel" aria-labelledby="wel-h">
  <div class="au-wel-txt rv">
    <p class="au-k au-k--light">The welcome</p>
    <h2 class="au-h au-h--light" id="wel-h">Hospitality with <em>a personal touch.</em></h2>
    <p>The Breez team welcomes guests at reception, looks after the rooms, serves the restaurant and bar, and sets up meetings and celebrations.</p>
  </div>
  <div class="au-wel-list rv">
    <ol><li><span>01</span>Wi-Fi throughout the building</li><li><span>02</span>Secure parking on site</li><li><span>03</span>Restaurant and pool bar</li><li><span>04</span>Close to the Uganda border</li></ol>
    <a class="au-link au-link--light" href="contact.html">Talk to reception</a>
  </div>
  <figure class="au-wel-ph">{img('staff-team-welcome', '(max-width:1000px) 100vw, 45vw')}</figure>
</section>

<section class="au-stay" aria-labelledby="stay-h">
  <div class="au-stay-txt rv">
    <p class="au-k">Accommodation</p>
    <h2 class="au-h au-h--xl" id="stay-h">Your stay <em>begins here.</em></h2>
    <p>Standard Single, Double, Deluxe and King rooms. Choose your dates and room, send the request, and reception confirms by WhatsApp or email.</p>
    <div class="au-acts">
      <a class="btn btn--book" href="book.html">{ICON['cal']} Book a room</a>
      <a class="btn" href="rooms.html">Explore accommodation</a>
    </div>
    <a class="au-link" href="{wa('Hello The Breez Hotel, I would like to enquire about a stay.')}" target="_blank" rel="noopener">Enquire about your stay</a>
    <p class="au-reach">Reception <a href="{TEL}">{PHONE_DISPLAY}</a> &middot; <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  </div>
  <div class="au-stay-gal">
    <figure class="g1" data-reveal="up">{img('room-four-poster-window', '(max-width:760px) 100vw, 34vw')}</figure>
    <figure class="g2" data-reveal="up">{img('bed-detail', '(max-width:760px) 50vw, 18vw')}</figure>
    <figure class="g3" data-reveal="up">{img('bathroom-shower', '(max-width:760px) 50vw, 18vw')}</figure>
    <figure class="g4" data-reveal="up">{img('room-net-portrait', '(max-width:760px) 50vw, 18vw')}</figure>
  </div>
</section>

<section class="au-ev" aria-labelledby="ev-h">
  <figure class="au-ev-ph">{img('hall-banquet-gold', '100vw')}</figure>
  <div class="au-ev-in">
    <div class="rv"><p class="au-k au-k--light">Meetings, conferences &amp; celebrations</p>
      <h2 class="au-h au-h--light au-h--xl" id="ev-h">Bring your next gathering <em>to life.</em></h2></div>
    <div class="au-ev-side rv">
      <p>Meeting halls with a projector and Wi-Fi, banquet set-ups, and lawns and marquees for weddings and garden parties, with catering from the hotel kitchen.</p>
      <div class="au-acts">
        <a class="btn btn--book" href="meetings.html">Plan an event</a>
        <a class="btn btn--light" href="meetings.html#enquire">Enquire about conferences</a>
      </div>
      <a class="au-link au-link--light" href="{wa('Hello The Breez Hotel, I would like to discuss an event.')}" target="_blank" rel="noopener">Discuss your event on WhatsApp</a>
    </div>
  </div>
</section>"""

# ---------------------------------------------------------------------------- rooms
# The Rooms page reproduces the construction of the supplied Dev.UN recording, section by section, with the Breez's
# own content: the opening composition (a small three-line label at the upper left, a two-line heading whose second
# line steps in, the brand at the upper right, a large photograph under a fine offset outline with a faint number,
# descriptive text at the lower left); "Our rooms" as its numbered services (image and text alternating sides);
# "About the hotel" as its company figures; "Inside the rooms" as its portfolio (a dominant tall photograph, the
# name and words, label/value pairs by a fine rule, a large faint number, touching photographs); and its closing.
# Elements slide into place from their own side as they scroll in ([data-glide], effects.js), as in the recording.
# Room facts come from ROOMS only. Photographs are rooms at The Breez, not tied to a specific category.

# Opening slides: (photo, room anchor or None, name, note). The last two are Unsplash photographs shown for
# atmosphere, labelled as such and credited on the slide and on the credits page.
RH = [
    ('room-four-poster-window', 'double', 'Double Room', 'Photographed at The Breez'),
    ('bed-detail', 'single', 'Standard Single', 'Photographed at The Breez'),
    ('room-grey-bedding', 'deluxe', 'Deluxe Room', 'Photographed at The Breez'),
    ('room-fridge-tv', 'king', 'King Room', 'Photographed at The Breez'),
    ('bedroom-sunlit-linen', None, 'Morning light', 'Illustration, not The Breez &middot; Photo: Isaac Martin / Unsplash'),
    ('nightstand-honey-wood', None, 'Evening calm', 'Illustration, not The Breez &middot; Photo: Ronnarit Jirathanyakorn / Unsplash'),
]
ARROW_NE = '<svg class="rp-ne" viewBox="0 0 12 12" aria-hidden="true"><path d="M2 10L10 2M4 2h6v6"/></svg>'
RP_MARK = '<span class="rp-mark" aria-hidden="true">' + BM.pavilion('rp-mark-emb') + '<span>The Breez</span></span>'


def rp_btn(href_, label, extra=''):
    return f'<a class="rp-btn" href="{href_}"{extra}>{label} {ARROW_NE}</a>'


def rp_head(hid, aside, l1, l2, tag='h2'):
    """The reference's section opening: a small three-line label at the upper left, a large two-line heading whose
    lines arrive from opposite sides and settle with the second stepped in, the brand at the upper right."""
    return (f'<header class="rp-head"><p class="rp-aside" data-glide="l">{aside}</p>'
            f'<{tag} id="{hid}" class="rp-h"><span class="rp-h1" data-glide="l" data-amt="1.6">{l1}</span> <span class="rp-h2" data-glide="r" data-amt="1.6">{l2}</span></{tag}>'
            f'{RP_MARK}</header>')


def rooms_hero():
    """The opening, restored from the 27 Nov recording (as built in ddda72b)."""
    n = len(RH)
    slides = ''.join(
        f'<figure class="rh-slide{" on" if i == 0 else ""}" role="group" aria-roledescription="slide" aria-label="{i + 1} of {n}"'
        f'{"" if i == 0 else " aria-hidden=\"true\""} data-note="{note}" data-title="{name}">'
        f'{img(k, "100vw", eager=(i == 0))}</figure>' for i, (k, a, name, note) in enumerate(RH))
    index = {a: i for i, (k, a, *_) in enumerate(RH) if a}
    tabs = ''.join(f'<li><button type="button" class="rh-tab{" on" if index[a] == 0 else ""}" data-rh-go="{index[a]}" aria-pressed="{"true" if index[a] == 0 else "false"}">{ROOMS[a]["Room"]}</button></li>'
                   for a in ('single', 'double', 'deluxe', 'king'))
    dots = ''.join(f'<button type="button" class="rh-dot{" on" if i == 0 else ""}" data-rh-dot="{i}" aria-label="Slide {i + 1}: {name}" aria-current="{"true" if i == 0 else "false"}"></button>'
                   for i, (k, a, name, note) in enumerate(RH))
    arrow = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{"M15 5l-7 7 7 7" if d < 0 else "M9 5l7 7-7 7"}"/></svg>'
    return f'''<section class="rp-hero" data-rh aria-roledescription="carousel" aria-labelledby="rooms-h1">
  <span class="rp-edge" data-hero-edge aria-hidden="true"></span>
  <div class="rp-slides">{slides}</div>
  <div class="rp-shade" aria-hidden="true"></div>
  <div class="rp-hero-in">
    <div class="rp-crumb">{crumb('Rooms')}</div>
    <div class="rp-copy"><h1 id="rooms-h1" class="rp-title"><span class="rp-t1">Rooms</span><span class="rp-t2">Four kinds of room<br>around a garden of palms</span></h1>
    {rp_btn('book.html', 'Request a booking')}</div>
    <ol class="rp-list" aria-label="Show a room">{tabs}</ol>
    <p class="rp-script">at The Breez</p>
    <div class="rp-ctl">
      <span class="rp-count" aria-hidden="true"><b data-rh-num>01</b> / {n:02d}</span>
      <button type="button" class="rh-btn" data-rh-prev aria-label="Previous slide">{arrow(-1)}</button><span class="rh-dots">{dots}</span><button type="button" class="rh-btn" data-rh-next aria-label="Next slide">{arrow(1)}</button>
      <button type="button" class="rh-btn rh-play" data-rh-play aria-pressed="false" aria-label="Pause slideshow"><svg viewBox="0 0 24 24" aria-hidden="true" class="i-pause"><path d="M9 6v12M15 6v12"/></svg><svg viewBox="0 0 24 24" aria-hidden="true" class="i-play"><path d="M8 5l11 7-11 7z"/></svg></button>
    </div>
    <p class="rp-note" data-rh-note>{RH[0][3]}</p>
  </div>
  <p class="sr-only" aria-live="polite" data-rh-live></p>
</section>'''


def rooms():
    def req(k):
        return f'<a class="rp-req" href="book.html?room={ROOMS[k]["Room"].replace(" ", "+")}" data-book="{k}">Book this room {ARROW_NE}</a> <a class="rp-req rp-req--soft" href="#{k}-details">Details and price</a>'
    def ph(key, cls, sizes):
        return f'<figure class="rp-ph {cls}">{img(key, sizes)}</figure>'
    SAY = {r['id']: html.escape(r['description']) for r in R}
    def facts(k):
        d = ROOMS[k]; f = []
        if d['Balcony'] == 'Listed': f.append('Balcony')
        if d['Air conditioning'] == 'Listed': f.append('Air conditioning')
        f.append(d['View'])
        if d['Breakfast'].startswith('Included'): f.append('Breakfast included')
        return ' &middot; '.join(f)
    ORDER = ROOM_ORDER
    def art(name, cls, pan='0.04', glide='r'):
        return (f'<figure class="rp-art {cls}" aria-hidden="true" data-pan="{pan}" data-glide="{glide}">'
                f'<img src="images/rooms-art/{name}.svg" alt="" loading="lazy" decoding="async"></figure>')

    # 02 our rooms, as the reference's numbered services
    SVC = {'single': 'bed-detail', 'double': 'room-four-poster-2', 'deluxe': 'room-grey-bedding', 'king': 'room-fridge-tv'}
    svc = ''.join(f'''<article class="rp-s rp-s--{"a" if i % 2 == 0 else "b"}" aria-labelledby="s-{k}-h">
    <span class="rp-mg" aria-hidden="true"><b>{i + 1:02d}</b>{ROOMS[k]["Room"]}</span>
    <div class="rp-s-text" data-glide="{"l" if i % 2 == 0 else "r"}"><h3 id="s-{k}-h" class="rp-s-name">{ROOMS[k]["Room"]}</h3><p>{SAY[k]}</p><a class="rp-more" href="#{k}">The room in detail</a></div>
    <div class="rp-s-media" data-glide="{"r" if i % 2 == 0 else "l"}"><span class="rp-frame" aria-hidden="true"></span><span class="rp-n" aria-hidden="true">{i + 1:02d}</span>{ph(SVC.get(k, RID[k]['photos'][0]), "rp-s-ph", "(max-width:760px) 100vw, 38vw")}</div>
  </article>''' for i, k in enumerate(ORDER))
    our = f'''<section class="rp-our" aria-labelledby="our-h">
  {rp_head('our-h', 'Room details as listed<br>on Booking.com; reception<br>confirms room and rate', 'Our', 'rooms')}
  <div class="rp-shadow" aria-hidden="true"></div>
  {art('palm-frond', 'rp-art--frond', '-0.05')}
  {art('arcade', 'rp-art--arcade', '0.04')}
  {svc}
  <div class="rp-our-cta" data-glide="l">{rp_btn('book.html', 'Request a booking')}</div>
</section>'''

    # 05 inside the rooms, as the reference's portfolio
    PF = {'single': ('single-room', 'bathroom-toilet-basin', 'room-desk'),
          'double': ('room-double', 'room-portrait', 'room-four-poster-window'),
          'deluxe': ('room-net-portrait', 'room-desk-armchair', 'bed-towel-art-2'),
          'king': ('room-vanity', 'room-tv-fridge', 'bathroom-shower')}
    def rate(k):   # from content/site.json; until the hotel approves a price it reads "On request"
        amt, basis = rate_line(RID[k])
        return f'{amt}<small>{"per night, with breakfast" if shown(RID[k]["rates"][basis]) else "confirmed by reception"}</small>'
    def project(i, k):
        a, b, c = PF.get(k, (RID[k]['photos'] * 3)[:3]); v = 'a' if i % 2 == 0 else 'b'
        extra = {'single': '<div class="rp-wash rp-wash--sage" aria-hidden="true"></div>' + art('sprig', 'rp-art--sprig-s', '-0.04', 'l'),
                 'double': art('arcade', 'rp-art--arcade-d', '0.03'),
                 'deluxe': '<div class="rp-wash rp-wash--sand" aria-hidden="true"></div>' + art('sprig', 'rp-art--sprig-d', '-0.05'),
                 'king': '<div class="rp-band" aria-hidden="true"></div>' + art('palm-frond', 'rp-art--frond-k', '-0.05')}.get(k, '')
        return f'''<article class="rp-p rp-p--{v} rp-p--{k}" id="{k}" aria-labelledby="{k}-h">
    {extra}
    <span class="rp-p-frame rp-p-frame--1" aria-hidden="true"></span><span class="rp-p-frame rp-p-frame--2" aria-hidden="true"></span>
    <div class="rp-p-text" data-glide="{"r" if v == "a" else "l"}"><p class="rp-p-k">Room <i>No.</i> {i + 1:02d} &middot; sleeps {ROOMS[k]["Sleeps"].split()[0]}</p><h3 id="{k}-h" class="rp-p-name">{ROOMS[k]["Room"]}</h3><p class="rp-p-say">{SAY[k]}</p><p class="rp-p-facts">{facts(k)}</p>{req(k)}</div>
    <dl class="rp-meta" data-glide="r"><div><dt>bed</dt><dd>{ROOMS[k]["Bed"]}</dd></div><div><dt>sleeps</dt><dd>{ROOMS[k]["Sleeps"]}</dd></div><div class="rp-rate"><dt>rate</dt><dd>{rate(k)}</dd></div></dl>
    <span class="rp-n rp-n--p" aria-hidden="true" data-glide="r">{i + 1:02d}</span>
    <div class="rp-p-a" data-glide="{"l" if v == "a" else "r"}">{ph(a, "", "(max-width:760px) 100vw, 28vw")}</div>
    <div class="rp-p-b" data-glide="{"r" if v == "a" else "l"}">{ph(b, "", "(max-width:760px) 60vw, 36vw")}</div>
    <div class="rp-p-c" data-glide="r">{ph(c, "", "(max-width:760px) 40vw, 30vw")}</div>
  </article>'''
    # 06 the closing, as the reference's final photograph
    closing = f'''<section class="rp-close" aria-labelledby="close-h">
  <figure class="rp-close-ph">{img('room-four-poster-window', '100vw')}</figure>
  {art('palm-frond', 'rp-art--close', '-0.04', 'l')}
  <div class="rp-close-in">
    <p class="rp-close-aside" data-glide="l">Tell reception<br>your dates and the<br>room you would like</p>
    <h2 id="close-h" class="rp-close-h" data-glide="r"><span>Stay</span><span>a little</span><span>longer</span></h2>
    <a class="rp-close-tel" href="{TEL}" data-glide="r">{PHONE_DISPLAY}</a>
    <div class="rp-close-btn" data-glide="r">{rp_btn('book.html', 'Request a booking')}</div>
    <p class="rp-close-foot">Reception confirms<br>availability and the rate.<br><a href="{WA}" target="_blank" rel="noopener">Ask on WhatsApp</a></p>
  </div>
</section>'''
    portfolio = f'''<section class="rp-port" aria-labelledby="port-h">
  {rp_head('port-h', 'Every room<br>photographed<br>at The Breez', 'Inside', 'the rooms')}
  {''.join(project(i, k) + dossier(i, k) for i, k in enumerate(ORDER))}
  <p class="rp-port-note">Photographs show rooms at The Breez; furniture and layout vary by category.</p>
</section>'''
    return rooms_hero() + '\n' + jump() + '\n' + our + '\n' + portfolio + '\n' + compare() + '\n' + packages() + '\n' + good_to_know() + '\n' + closing


def rate_line(r):
    """The room's price: the double-use rate (single use for single rooms) when shown, otherwise 'On request'."""
    basis = 'single' if r['sleeps']['value'] == 1 else 'double'
    return fact(f'rooms.{r["id"]}.rates.{basis}', r['rates'][basis], 'On request', 'kes'), basis


def dossier(i, k):
    """Below each room's composition: price, the facts guests ask about first, actions, the room's photographs and
    everything else in an expandable list. Values come from content/site.json (shown only when confirmed or listed)."""
    r = RID[k]; name = r['name']
    amt, basis = rate_line(r)
    rows = [('Bed', 'bed'), ('Sleeps', 'sleeps'), ('View', 'view'), ('Balcony', 'balcony'), ('Cooling', 'climate'),
            ('Bathroom', 'bathroom'), ('Size', 'size'), ('Breakfast', 'breakfast')]
    facts = ''.join(f'<div><dt>{lab}</dt><dd>{fact(f"rooms.{k}.{key}", r[key])}{"" if key != "sleeps" else (" guest" if r[key]["value"] == 1 else " guests")}</dd></div>'
                    for lab, key in rows if shown(r[key]))
    who = 'one' if basis == 'single' else 'two'
    photos = ''.join(f'<a class="rd-th" href="{IMAGES[p]["rel"]}-1600.webp" data-alt="{html.escape(ALT.get(p, name), quote=True)}" data-caption="{html.escape(name + " · " + ALT.get(p, ""), quote=True)}">{img(p, "(max-width:760px) 30vw, 11vw")}</a>'
                     for p in r['photos'] if p in IMAGES)
    for p in r['photos']: USED.add(p)
    am = ''.join(f'<li>{html.escape(a["label"])}</li>' for a in r['amenities'] if a['status'] in SHOWN)
    plans = ''.join(f'<li><b>{html.escape(m["name"])}</b> {fact(f"meal_plans.{m["id"]}.price", m["price"], "price with your quote", "kes")}<small>{html.escape(m["desc"])}</small></li>' for m in CONTENT['meal_plans'])
    pol = {p['id']: p for p in CONTENT['policies']}
    def line(pid):
        p = pol[pid]
        return f'<li><b>{p["label"]}</b> {fact(f"policies.{pid}", p, "")}{"" if shown(p) else ask(p["ask"], "Ask us", "ask ask--in")}</li>'
    extra = fact(f'rooms.{k}.extra_bed', r['extra_bed'], '')
    q = f'I would like to ask about the {name}. Is it available for my dates?'
    return f'''<div class="rd rd--{r["accent"]}" id="{k}-details" data-room="{k}" data-room-name="{html.escape(name, quote=True)}">
    <div class="rd-price" data-glide="l"><p class="rd-k">Per night</p><p class="rd-amt">{amt}</p><p class="rd-note">Room and breakfast for {who}, taxes included. Reception confirms the rate for your dates.</p></div>
    <dl class="rd-facts" data-glide="r">{facts}</dl>
    <div class="rd-act" data-glide="r">
      {rp_btn(f'book.html?room={name.replace(" ", "+")}', 'Book this room', f' data-book="{k}"')}
      <a class="rd-link" href="{wa("Hello, The Breez. " + q)}" target="_blank" rel="noopener">Ask about this room</a>
      <button type="button" class="rd-link" data-photos="{k}">View photographs <span aria-hidden="true">({len(r["photos"])})</span></button>
      <button type="button" class="rd-link" data-compare-add="{k}">Compare with other rooms</button>
    </div>
    <div class="rd-strip" data-lightbox aria-label="Photographs of the {html.escape(name)}">{photos}</div>
    <details class="rd-more"><summary>Everything about the {html.escape(name)}</summary>
      <div class="rd-cols">
        <div><h4>In the room</h4><ul class="rd-list">{am}</ul></div>
        <div><h4>Meals</h4><ul class="rd-list rd-list--plans">{plans}</ul></div>
        <div><h4>Good to know</h4><ul class="rd-list">{line("checkin")}{line("checkout")}{line("children")}{line("cancellation")}{f"<li><b>Extra guest</b> {extra}</li>" if shown(r["extra_bed"]) else ""}</ul>
          <p class="rd-ask">Something else? {ask(q, "Ask reception on WhatsApp", "ask")}</p></div>
      </div>
    </details>
  </div>'''


def jump():
    """A slim index under the opening: each room, then the comparison, packages and practical details."""
    rooms_ = ''.join(f'<li><a href="#{r["id"]}">{html.escape(r["name"])}</a></li>' for r in R)
    return f'''<nav class="rj" aria-label="On this page"><ol>{rooms_}<li class="rj-sep" aria-hidden="true"></li><li><a href="#compare">Compare rooms</a></li><li><a href="#packages">Packages</a></li><li><a href="#good-to-know">Good to know</a></li><li><a href="gallery.html#rooms">All photographs</a></li></ol></nav>'''


def compare():
    """A comparison of every room by what guests ask first. On phones the table scrolls sideways with the first column
    held; the checkboxes narrow it down to the rooms being considered."""
    cols = R
    def cell(r, key):
        f = r[key]
        if key == 'sleeps': return fact(f'rooms.{r["id"]}.sleeps', f, '—') + (' guest' if f['value'] == 1 else ' guests')
        return fact(f'rooms.{r["id"]}.{key}', f, 'Ask us')
    def ac(r): return fact(f'rooms.{r["id"]}.climate', r['climate'], 'Ask us')
    rows = [('Rate per night', lambda r: rate_line(r)[0]),
            ('Bed', lambda r: cell(r, 'bed')), ('Sleeps', lambda r: cell(r, 'sleeps')), ('View', lambda r: cell(r, 'view')),
            ('Air conditioning', ac), ('Balcony', lambda r: cell(r, 'balcony')), ('Bathroom', lambda r: cell(r, 'bathroom')),
            ('Breakfast', lambda r: cell(r, 'breakfast')), ('Extra bed', lambda r: fact(f'rooms.{r["id"]}.extra_bed', r['extra_bed'], 'Ask us')),
            ('Best for', lambda r: html.escape(r['best_for']))]
    head = ''.join(f'<th scope="col" data-col="{r["id"]}"><span class="rc-sw rc-sw--{r["accent"]}" aria-hidden="true"></span>{html.escape(r["name"])}</th>' for r in cols)
    body = ''.join(f'<tr><th scope="row">{lab}</th>' + ''.join(f'<td data-col="{r["id"]}">{fn(r)}</td>' for r in cols) + '</tr>' for lab, fn in rows)
    acts = '<tr class="rc-act"><th scope="row"><span class="sr-only">Book</span></th>' + ''.join(
        f'<td data-col="{r["id"]}"><a href="book.html?room={r["name"].replace(" ", "+")}">Book</a> <a href="#{r["id"]}">See the room</a></td>' for r in cols) + '</tr>'
    picks = ''.join(f'<label class="rc-pk"><input type="checkbox" value="{r["id"]}" checked> {html.escape(r["name"])}</label>' for r in cols)
    return f'''<section class="rc" id="compare" aria-labelledby="cmp-h">
  {rp_head('cmp-h', 'Side by side:<br>price, beds<br>and comforts', 'Compare', 'the rooms')}
  <fieldset class="rc-pick" data-compare><legend>Rooms to compare</legend>{picks}</fieldset>
  <div class="rc-wrap" tabindex="0" role="region" aria-labelledby="cmp-h"><table class="rc-t"><thead><tr><td></td>{head}</tr></thead><tbody>{body}{acts}</tbody></table></div>
  <p class="rc-note">Rates are per room per night with breakfast; reception confirms the rate for your dates. Details as listed; ask us if anything matters for your stay.</p>
</section>'''


def packages():
    """Meal plans, extra guests and stays built around events: what a quote can include."""
    plan = ''.join(f'''<li class="pk-i"><span class="pk-n" aria-hidden="true">{i + 1:02d}</span><h3>{html.escape(m["name"])}</h3><p>{html.escape(m["desc"])}</p>
      <p class="pk-p">{fact(f"meal_plans.{m['id']}.price", m["price"], "Priced with your quote", "kes")}<small>{"" if m["price"]["value"] == 0 and shown(m["price"]) else html.escape(m["unit"])}</small></p></li>''' for i, m in enumerate(CONTENT['meal_plans']))
    ex = ''.join(f'<li><span>{html.escape(e["label"])}</span> {fact(f"extras.{e['id']}.price", e["price"], "ask us", "kes")}</li>' for e in CONTENT['extras'])
    return f'''<section class="pk" id="packages" aria-labelledby="pk-h">
  {rp_head('pk-h', 'Breakfast with every<br>room; add lunch and<br>dinner if you like', 'Stay', 'packages')}
  <ol class="pk-list">{plan}</ol>
  <div class="pk-more">
    <div class="pk-ex"><h3>Families and extra guests</h3><ul>{ex}</ul></div>
    <div class="pk-ev"><h3>Staying for an event?</h3><p>Conference delegates and wedding guests can stay on full board, with rooms held together. Ask for a group quotation with your event.</p>
      <p class="pk-links">{rp_btn('meetings.html#enquire', 'Plan an event')} <a class="rd-link" href="{wa('Hello, The Breez. I would like a quotation for a group stay.')}" target="_blank" rel="noopener">Group rates on WhatsApp</a></p></div>
  </div>
</section>'''


def good_to_know():
    """The practical questions, answered where the hotel has given or listed an answer; otherwise one tap asks."""
    items = ''.join(f'<div class="gk-i"><dt>{p["label"]}</dt><dd>{fact(f"policies.{p["id"]}", p, "")}{"" if shown(p) else ask(p["ask"], "Ask on WhatsApp", "ask")}</dd></div>'
                    for p in CONTENT['policies'])
    return f'''<section class="gk" id="good-to-know" aria-labelledby="gk-h">
  <div class="gk-in"><h2 id="gk-h" class="gk-h"><span>Good</span> <em>to know</em></h2>
  <p class="gk-sub">Before you arrive. Details marked as listed come from our booking-platform listings; reception confirms anything else in a reply.</p>
  <dl class="gk-l">{items}</dl>
  <p class="gk-more"><a href="faq.html">More questions and answers</a> · <a href="contact.html#directions">Directions to the hotel</a></p></div>
</section>'''


def pools():
    steps = [('pool-umbrellas-above', 'The main pool', 'Lanes of clear water in a court of palms, ringed by umbrellas and loungers.'),
             ('kids-pool-umbrellas', 'The kids’ pool', 'A shallow pool alongside the main one, so families can swim together.'),
             ('poolside-tables', 'Poolside tables', 'Lunch, fresh juice and drinks from the bar, served at the water’s edge.'),
             ('pool-loungers', 'Afternoons on the deck', 'Loungers and shade for long afternoons in the sun.')]
    media = ''.join(f'{ph(k, "on" if i == 0 else "", "50vw", alt=ALT[k])}' for i, (k, a, b) in enumerate(steps))
    st = ''.join(f'<div class="ss-step" data-step="{i}">{ph(k, "ph-m", "100vw")}<span class="label label--light">0{i+1}</span><h2>{a}</h2><p class="lead" style="color:#DCEFF3">{b}</p></div>' for i, (k, a, b) in enumerate(steps))
    PD = [('pool-garden-view', 'A moment by the water'), ('pool-lanes-2', 'Your place in the sun'), ('pool-terrace-kids-pool', 'Slow afternoons, beautiful views'), ('pool-lawn-view', 'Water, lawn and open sky'), ('kids-pool-building', 'Room for the little ones'), ('pool-fence-umbrellas', 'Shade by the pool')]
    return f'''<section class="hx-pools" aria-labelledby="pools-h1">
  {hx('pool-loungers', '', '100vw', eager=True)}
  <div class="hx-pools-in">{crumb('Pools')}<span class="hx-k hx-k--light hx-a1">03 · Water &amp; shade</span><h1 class="hx-title" id="pools-h1"><span data-split="chars" style="display:block">Pools</span><em class="italic hx-a3">in the palm court</em></h1><p class="hx-sub hx-a3">A main pool and a kids’ pool, with loungers, umbrellas and food from the bar.</p></div>
  <div class="hx-rail glow-cool" aria-label="More pool photographs">{hx('pool-lanes', 'mask-pill fx-ripple', '(max-width:760px) 33vw, 220px')}{hx('kids-pool-umbrellas', 'mask-pill fx-ripple', '(max-width:760px) 33vw, 220px')}{hx('pool-top-down', 'mask-pill fx-ripple', '(max-width:760px) 33vw, 220px')}</div>
</section>
<section class="sec sec--pool" aria-label="The pools">
  <div class="wrap sticky-story"><div class="ss-media">{media}</div><div class="ss-steps">{st}</div></div>
</section>
<section class="sec pd" aria-labelledby="col-h">
  <div class="wrap">
    <div class="pd-wrap" data-pooldays tabindex="0" aria-roledescription="carousel" aria-label="Pool days photographs">
      <p class="pd-word" aria-hidden="true"><span>Pool</span><span>days</span></p>
      <div class="pd-stage" data-lightbox>{''.join(f'<a class="pd-card{" pd-p" if IMAGES[k]["h"] > IMAGES[k]["w"] else ""}" href="{IMAGES[k]["rel"]}-1600.webp" data-alt="{html.escape(ALT.get(k, c), quote=True)}" data-caption="{html.escape(ALT.get(k, c), quote=True)}" data-cap="{html.escape(c, quote=True)}"><span class="pd-mat">{img(k, "(max-width:760px) 74vw, 500px", eager=(i == 0))}</span></a>' for i, (k, c) in enumerate(PD))}</div>
      <div class="pd-meta"><span class="hx-k">Pool days</span><h2 id="col-h">Water, shade and a juice</h2><p class="pd-cap" aria-live="polite">{PD[0][1]}</p></div>
      <div class="pd-ctl" role="group" aria-label="Slideshow controls">
        <button type="button" data-prev aria-label="Previous photo"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button>
        <span class="pd-count"><b data-count>01</b> / {len(PD):02d}<i class="pd-prog"><i data-prog></i></i></span>
        <button type="button" data-pause aria-pressed="false" aria-label="Pause slideshow"><svg viewBox="0 0 24 24" aria-hidden="true" class="i-pause"><path d="M9 6v12M15 6v12" stroke="currentColor" stroke-width="1.8"/></svg><svg viewBox="0 0 24 24" aria-hidden="true" class="i-play"><path d="M8 5l11 7-11 7z" fill="currentColor"/></svg></button>
        <button type="button" data-full aria-label="View photo full screen"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button>
        <button type="button" data-next aria-label="Next photo"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button>
      </div>
    </div>
  </div>
</section>
<section class="sec sec--pool" aria-labelledby="pi-h">
  <div class="wrap">
    {head('Good to know', '<span id="pi-h">Before you swim</span>', '', light=True)}
    <div class="pl-info rv">
      <div><span class="label label--light">Who</span><b>{fact('pools.pool_guests', P('pool_guests'), 'Hotel guests')}</b><p>Day visitors: {told('pools.pool_visitors', P('pool_visitors'), 'ask about a day visit')}</p></div>
      <div><span class="label label--light">Families</span><b>Kids’ pool</b><p>Children should be supervised by an adult.</p></div>
      <div><span class="label label--light">Hours</span><b>{fact('pools.pool_hours', P('pool_hours'), 'Daytime')}</b><p>{'' if shown(P('pool_hours')) else ask(P('pool_hours')['ask'], 'Ask today&rsquo;s pool hours')}</p></div>
      <div><span class="label label--light">Safety</span><b>{fact('pools.pool_lifeguard', P('pool_lifeguard'), 'Swim with care')}</b><p>{'' if shown(P('pool_lifeguard')) else ask(P('pool_lifeguard')['ask'], 'Ask whether a lifeguard is on duty')}</p></div>
    </div>
    <div class="btn-row" style="margin-top:40px"><a class="btn btn--book" href="book.html">Request a booking</a><a class="btn btn--light" href="{wa('Hello, The Breez. Can day visitors use the pool, and what is the charge?')}" target="_blank" rel="noopener">Ask about day visits</a><a class="btn btn--light" href="meetings.html?event=Birthday#enquire">A pool party or birthday</a></div>
  </div>
</section>'''

def menu_list():
    """The kitchen's menu, once its items are approved in the dashboard (Dining). Empty until then."""
    items = [m for m in CONTENT['dining'].get('menu', []) if m.get('status') in SHOWN]
    if not items: return ''
    groups = {}
    for m in items: groups.setdefault(m.get('section') or 'Menu', []).append(m)
    out = ''.join(f'<div class="ml-g"><h3>{html.escape(g)}</h3><ul>' + ''.join(
        f'<li><span>{html.escape(m["name"])}<small>{html.escape(m.get("desc", ""))}</small></span>'
        f'<b>{kes(m["price"]["value"]) if shown(m.get("price", {})) else ""}</b></li>' for m in ms) + '</ul></div>' for g, ms in groups.items())
    return f'<div class="ml" id="menu">{out}</div>'

def dining():
    strip = [('food-lunch-by-water', 'Lunch by the water'), ('food-salmon-plate', 'Colour on the plate'), ('drink-mocktails-sunlit', 'Mocktails'),
             ('food-burger-fries', 'Light bites'), ('food-breakfast-bowls', 'Morning'), ('food-table-set', 'Evening'), ('food-overhead-plate', 'Plated')]
    sf = ''.join(f'<figure>{hx(k, "", "(max-width:760px) 80vw, 30vw")}<figcaption>{c}</figcaption></figure>' for k, c in strip)
    # the opening, after the chosen reference (a full-bleed atmospheric photograph, an editorial serif headline at the
    # left, one small rectangular button): an illustrative Pexels photograph, credited on it and on the credits page
    return f'''<section class="dn-hero" aria-labelledby="dine-h1">
  <figure class="dn-hero-ph">{img('food-plate-teal', '100vw', eager=True)}</figure>
  <div class="dn-hero-shade" aria-hidden="true"></div>
  <div class="dn-hero-in">
    <div class="dn-crumb">{crumb('Dining')}</div>
    <div class="dn-hero-copy">
      <p class="dn-k">04 &middot; The Breez &middot; Dining</p>
      <h1 class="dn-h" id="dine-h1">Restaurant <em>&amp;</em> bar</h1>
      <p class="dn-sub">Kenyan and international food, drinks from the bar and tables by the pool.</p>
      <dl class="dn-meta"><div><dt>Breakfast</dt><dd>With stays, as listed</dd></div><div><dt>Poolside</dt><dd>Meals and juice</dd></div><div><dt>Events</dt><dd>Catering</dd></div></dl>
      <a class="dn-btn" href="{WA}" target="_blank" rel="noopener">{ICON['wa']}Reserve a table on WhatsApp</a>
    </div>
    <p class="dn-credit">Illustrative photograph, not The Breez &middot; Adriano Bragi / Pexels</p>
  </div>
</section>
{subnav([('#breakfast', 'Breakfast'), ('#lunch-dinner', 'Lunch and dinner'), ('#bar', 'The bar'), ('#groups', 'Group dining'), ('#catering', 'Catering'), (wa('Hello, The Breez. What is on the menu today?'), 'Today&rsquo;s menu')])}
<section class="sec" aria-labelledby="plates-h">
  <div class="wrap">{head('Dining mood', '<span id="plates-h" data-split="words">At the table</span>', '<div class="strip-ctl" data-strip="plates"><button type="button" data-dir="prev" aria-label="Previous photos">←</button><button type="button" data-dir="next" aria-label="Next photos">→</button></div>')}</div>
  <div class="strip" id="plates" tabindex="0" aria-label="Food photographs, scroll sideways" data-stagger>{sf}</div>
  <div class="wrap"><p class="note" style="margin-top:18px">These photographs set the mood and are not dishes from the Breez menu. {ask('What is on the menu today?', 'Ask for today’s menu')}.</p></div>
</section>
<section class="de" aria-labelledby="de-h">
  <header class="de-intro">
    <p class="de-k rv">The Breez experience</p>
    <h2 class="de-h" id="de-h" data-split="lines">A taste of <em>the good life.</em></h2>
    <p class="de-lead rv">Some moments are best remembered around a table. From leisurely afternoons beside the pool to beautifully prepared spreads shared at special gatherings, discover the pleasure of dining at The Breez.</p>
  </header>
  <article class="de-one" aria-labelledby="de1-h">
    <figure class="de-ph de-one-ph" data-reveal="up">{img('poolside-meal-juice', '(max-width:760px) 100vw, 62vw')}</figure>
    <div class="de-txt rv"><span class="de-n">01</span><p class="de-label">Beside the pool</p><h3 class="de-t" id="de1-h">A little sunshine, served.</h3><p>Fresh flavours, refreshing drinks and the pleasure of a leisurely meal beside the pool. Sometimes, the best part of the day is simply slowing down and enjoying the moment.</p></div>
  </article>
  <article class="de-two" aria-labelledby="de2-h">
    <div class="de-in">
      <figure class="de-ph de-two-ph" data-reveal="up">{img('buffet-decor', '(max-width:760px) 72vw, 30vw')}</figure>
      <div class="de-txt rv"><span class="de-n">02</span><p class="de-label">Gather around</p><h3 class="de-t" id="de2-h">Made for moments worth gathering.</h3><p>Beautifully arranged dining spreads bring an extra touch of occasion to celebrations and special gatherings. A welcoming table makes every gathering feel a little more special.</p></div>
    </div>
  </article>
  <article class="de-three" aria-labelledby="de3-h">
    <div class="de-in">
      <figure class="de-ph de-three-ph" data-reveal="up">{img('buffet-samosa-chapati', '(max-width:760px) 80vw, 32vw')}</figure>
      <div class="de-card rv"><span class="de-n">03</span><p class="de-label">The art of hospitality</p><h3 class="de-t" id="de3-h">Something lovely to look forward to.</h3><p>An inviting selection of dishes, thoughtfully presented and ready to be enjoyed together. Because good food has a way of bringing people closer.</p></div>
    </div>
  </article>
  <p class="de-close rv">Good food. Beautiful surroundings. <em>Moments worth remembering.</em></p>
</section>
<section class="sec sec--stone" aria-labelledby="menu-h">
  <div class="wrap">
    <div class="menu-card rv">
      <h2 id="menu-h">Through the day</h2><span class="label">The Breez Hotel · Busia</span>
      <div class="mc" id="breakfast"><span class="label">Morning</span><h3>Breakfast</h3><p>Included with room stays, as listed on Booking.com.</p><p class="mc-h">{told('dining.hours.breakfast', DH('breakfast'), 'Ask breakfast times')}</p></div>
      <div class="mc" id="lunch-dinner"><span class="label">Restaurant</span><h3>Lunch &amp; dinner</h3><p>Kenyan and international dishes.</p><p class="mc-h">{told('dining.hours.restaurant', DH('restaurant'), 'Ask the restaurant hours')} &middot; {ask('What is on the menu today?', 'Today’s menu')}</p></div>
      <div class="mc"><span class="label">Poolside</span><h3>By the water</h3><p>Meals, fresh juice and drinks served at the pool.</p><p class="mc-h">Room service: {told('dining.hours.room_service', DH('room_service'), 'ask')}</p></div>
      <div class="mc" id="catering"><span class="label">Events</span><h3>Catering</h3><p>Buffets and packages for meetings, weddings and parties.</p><p class="mc-h"><a class="ask" href="meetings.html?event=Catering#enquire">Ask for a catering quotation</a></p></div>
      {menu_list()}
      <p class="note">Menus, prices and opening hours come from the kitchen. {ask('Could you send me the menu and prices?', 'Ask for the menu on WhatsApp')}.</p>
    </div>
  </div>
</section>
<section class="bar-split" id="bar" aria-labelledby="bar-h">
  {ph('bar-shelves', '', '(max-width:760px) 100vw, 50vw')}
  <div class="rv"><span class="label label--light">The bar</span><h2 id="bar-h">Cold drinks, warm evenings</h2><p>A full bar with stools at the counter, ice buckets for the table and drinks carried out to the pool.</p><p class="bar-h">{told('dining.hours.bar', DH('bar'), 'Ask the bar hours')}</p><a class="btn btn--light" href="{wa('Hello, The Breez. I would like to reserve a table.')}" target="_blank" rel="noopener">Reserve a table on WhatsApp</a></div>
</section>
<section class="sec" id="groups" aria-labelledby="share-h">
  <div class="wrap find">
    <div class="rv"><span class="label">Gather</span><h2 class="h-l" id="share-h" style="margin:.3em 0 .5em">A table for everyone</h2><p class="lead">From a quick lunch to a long family dinner or an event buffet for hundreds, tell us what you are planning.</p><div class="btn-row" style="margin-top:20px"><a class="btn btn--solid" href="meetings.html?event=Catering#enquire">Plan a group meal</a><a class="btn" href="{wa('Hello, The Breez. I would like to book a table for a group.')}" target="_blank" rel="noopener">Book a group table on WhatsApp</a></div></div>
    {ph('group-dinner', 'ratio-4-3 rv', '(max-width:760px) 100vw, 50vw')}
  </div>
</section>'''

def event_form():
    return f'''<div class="form-panel" id="enquire">
  <div><span class="label">Enquiry</span><h2>Tell us about your event</h2><p class="muted" style="margin-top:8px">Reception replies with availability, set-up options and a quote.</p></div>
  <form class="form-grid" data-form="event" novalidate>
    <label class="field" data-label="Event type">Event type<select name="event" required><option value="">Choose…</option><option>Conference / meeting</option><option>Training / workshop</option><option>Corporate event</option><option>Wedding</option><option>Ruracio</option><option>Birthday</option><option>Garden party</option><option>Catering</option><option>Other</option></select></label>
    <label class="field" data-label="Preferred date">Preferred date<input type="date" name="date" required></label>
    <label class="field" data-label="Expected guests">Expected guests<input type="number" name="guests" min="1" inputmode="numeric" required></label>
    <label class="field" data-label="Preferred arrangement">Preferred arrangement<select name="setup"><option value="">Not sure</option><option>Classroom</option><option>Theatre</option><option>Banquet</option><option>Marquee on the lawn</option></select></label>
    <label class="field" data-label="Name">Your name<input type="text" name="name" autocomplete="name" required></label>
    <label class="field" data-label="Phone">Phone<input type="tel" name="phone" autocomplete="tel" required></label>
    <label class="field full" data-label="Email">Email<input type="email" name="email" autocomplete="email"></label>
    <label class="field full" data-label="Additional requirements">Additional requirements<textarea name="details" placeholder="Timings, food, equipment, accommodation…"></textarea></label>
    <fieldset class="field full" style="border:0;padding:0;margin:0"><legend>Send by</legend><div class="btn-row" style="text-transform:none;letter-spacing:0;font-weight:400"><label><input type="radio" name="channel" value="whatsapp" checked> WhatsApp</label><label><input type="radio" name="channel" value="email"> Email</label></div></fieldset>
    <div class="full"><button class="btn btn--book" type="submit">Send enquiry</button></div>
    <p class="note full">An enquiry is not a confirmed booking. Reception confirms availability, set-up and price by reply. {PRIVACY}</p>
  </form>
  {status_box()}
</div>'''

def status_box():
    # site.js swaps the heading and message for the channel used: WhatsApp, the email endpoint, or the guest's email app
    return f'''<div class="form-status" role="status" aria-live="polite"><b data-head>Your request is ready to send</b><p>Reference <strong data-ref></strong>. <span data-body>We opened WhatsApp with your details. Press send there. If it did not open, use one of these:</span></p><div class="btn-row"><a class="btn btn--wa" data-wa href="{WA}" target="_blank" rel="noopener">{ICON['wa']} Send on WhatsApp</a><a class="btn" data-mail href="mailto:{EMAIL}">{ICON['mail']} Send by email</a></div><p class="small">Nothing is booked yet. Reception confirms availability and rate by reply.</p></div>'''

def occasions():
    """08: what guests are planning, each opening the enquiry with its type chosen (meetings.html?event=...#enquire),
    and the packages whose prices the hotel has approved. Proposed prices stay in the dashboard."""
    ev = CONTENT['events']
    occ = ''.join(f'<li><a href="meetings.html?event={urllib.parse.quote_plus(o["form"])}#enquire" data-event="{html.escape(o["form"], quote=True)}">'
                  f'<span class="oc-n">{i:02d}</span><span class="oc-t">{html.escape(o["name"])}</span><span class="oc-d">{html.escape(o["desc"])}</span>'
                  f'<span class="oc-a">Ask for a quotation <span aria-hidden="true">&rarr;</span></span></a></li>' for i, o in enumerate(ev['occasions'], 1))
    pk = [x for x in ev['packages'] if shown(x['price'])]
    pkh = ('<dl class="oc-pk">' + ''.join(f'<div><dt>{html.escape(x["name"])}</dt><dd>{fact(f"events.packages.{x["id"]}.price", x["price"], "", "kes")} '
           f'<small>{html.escape(x["unit"])}. {html.escape(x["includes"])}</small></dd></div>' for x in pk) + '</dl>') if pk else           '<p class="oc-note">Every event is quoted for its date, numbers and set-up. Reception replies with a written quotation, usually the same day.</p>'
    return f'''<section class="oc" id="occasions" aria-labelledby="oc-h">
  <div class="oc-in">
    <p class="me-tier"><span>occasions &amp; quotations</span>08</p>
    <h2 id="oc-h" class="me-h2">What are you planning?</h2>
    <ol class="oc-l">{occ}</ol>
    {pkh}
    <p class="oc-more"><a class="me-link" href="gallery.html#events">Photographs of past events</a><a class="me-link" href="rooms.html#packages">Rooms for your guests</a><a class="me-link" href="dining.html#catering">Catering</a></p>
  </div>
</section>'''

def meetings():
    """Meetings & events: an editorial journey in the manner of Casa Angelina (full-screen opening, vertical
    letter statements, panoramic strips, small-and-large photograph pairs, a strip of tall photographs on a
    full-bleed chapter). Every word is the page's existing copy; the .mt2-* class names kept here are the
    hooks of the hall gallery and layout tabs in effects.js."""
    def pic(k, cls='', sizes='(max-width:760px) 100vw, 50vw', eager=False, extra=''):
        return f'<figure class="me-ph {cls}"{extra}>{img(k, sizes, eager)}</figure>'
    def vert(word, cls=''):
        return f'<span class="me-vert rv {cls}" aria-hidden="true">' + ''.join(f'<b style="--i:{i}">{c}</b>' for i, c in enumerate(word)) + '</span>'
    def tier(low, up):
        return f'<p class="me-tier"><span>{low}</span>{up}</p>'
    SPACES = ['hall-red-skirting', 'hall-screen', 'hall-projector']
    CONF = [('classroom', 'Classroom', 'hall-classroom-setup', 'Tables in rows facing the front, for training sessions and workshops where everyone takes notes.'),
            ('theatre', 'Theatre', 'hall-theatre-grey', 'Rows of chairs facing the screen, for talks, presentations and launches.'),
            ('banquet', 'Banquet', 'hall-banquet-red', 'Round tables dressed in your colours, for dinners, receptions and celebrations.')]
    OUT = ['courtyard-fountain-gazebos', 'courtyard-lawn-fountain', 'fountain-lawn-swing', 'garden-gazebo-roof', 'gazebo-cypress', 'walkway-cottages']   # the garden, played in place
    spaces = ''.join(f'<figure class="mt2-sp me-sp{" on" if i == 0 else ""}">{img(k, "(max-width:760px) 100vw, 52vw")}</figure>' for i, k in enumerate(SPACES))
    conf_imgs = ''.join(f'<figure class="mt2-cf-img me-cf-img{" on" if i == 0 else ""}" data-conf="{key}">{img(k, "(max-width:760px) 100vw, 58vw")}</figure>' for i, (key, t, k, d) in enumerate(CONF))
    conf_tabs = ''.join(f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-conf="{key}" data-title="{t}" data-desc="{html.escape(d, quote=True)}"><span>0{i+1}</span>{t}</button>' for i, (key, t, k, d) in enumerate(CONF))
    # three frames hold the six garden photographs and change on their own (effects.js, [data-live-strip]); no captions
    tw = twins(OUT)
    first = [k for i, k in enumerate(OUT) if tw[k] == k][:3]   # open on three different scenes
    strip = ''.join(f'<figure class="me-card">{img(k, "(max-width:760px) 44vw, 24vw")}</figure>' for k in first)
    strip_list = json.dumps([{'s': IMAGES[k]['rel'], 'a': ALT.get(k, ''), 'g': IMAGES[tw[k]]['rel']} for k in OUT], ensure_ascii=False)
    words = ''.join(f'<span>{w}</span>' for w in ['Conferences', 'Weddings', 'Training', 'Ruracio', 'Workshops', 'Garden parties'])
    HERO = ['hall-banquet-gold', 'cottage-courtyard-swing']   # the hotel's own photographs; the hall leads and is the one that settles into the composition
    hero_slides = ''.join(f'<figure class="me-ph me-hs{" on" if i == 0 else ""}"{"" if i == 0 else " aria-hidden=\"true\""}>{img(k, "100vw", i == 0)}</figure>' for i, k in enumerate(HERO))
    return f'''<section class="me-hero" data-me-hero aria-label="Meetings and events at The Breez">
  <span class="me-hero-edge" data-hero-edge aria-hidden="true"></span>
  <div class="me-stage">
    <p class="me-say">
      <span class="me-say-a">Gather</span>
      <span class="me-say-b">beautifully.</span>
      <span class="me-say-c">Every</span>
      <span class="me-say-d">detail matters.</span>
    </p>
    {pic('marquee-lawn', 'me-strip-ph', '(max-width:760px) 90vw, 75vw')}
    <span class="me-slot" aria-hidden="true"></span>
    <div class="me-hero-win">
      {hero_slides}
      <div class="me-hero-shade" aria-hidden="true"></div>
      <div class="me-hero-in">
        <div class="me-hero-crumb">{crumb('Meetings &amp; events')}</div>
        <h1 class="me-hero-script">Meetings &amp; events</h1>
        <p class="me-hero-k">05 &middot; Meetings &amp; events</p>
        <p class="me-hero-tag"><span>Halls &middot; Lawns &middot; Marquees</span>Projector and screen, Wi-Fi, full set-up and catering packages.</p>
        <a class="me-scroll" href="#meet-intro" aria-label="Scroll to the introduction"><i></i></a>
      </div>
    </div>
  </div>
</section>

<section class="me-state" aria-labelledby="meet-intro">
  <h2 id="meet-intro" class="me-h2 me-state-h">Make room for <em>something remarkable.</em></h2>
  <div class="me-state-side rv">
    <p class="me-lead">From important business gatherings to unforgettable celebrations, discover a setting for occasions worth remembering.</p>
    <div class="me-acts"><a class="me-link" href="#enquire">Send an enquiry</a><a class="me-link" href="{TEL}">Call {PHONE_DISPLAY}</a></div>
  </div>
  <p class="me-words" aria-label="Conferences, weddings, training, ruracio, workshops and garden parties.">{words}</p>
</section>

<section class="me-gd" aria-labelledby="intro-h">
  <figure class="me-gd-main" data-reveal="left">{img('cottage-courtyard-swing', '(max-width:760px) 100vw, 50vw')}</figure>
  <div class="me-gd-panel">
    <h2 id="intro-h" class="me-gd-h">The Garden Courtyard</h2>
    <figure class="me-gd-arch" data-reveal="up">{img('gazebo-steps', '(max-width:760px) 64vw, 22vw')}</figure>
    <p class="me-gd-p">A fountain lawn among white gazebos, paved walks and clipped hedges. Weddings, ruracio, birthdays and garden parties gather here, on the lawns and under marquees, with the set-up, Wi-Fi and food and drink packages arranged with the team.</p>
    <a class="me-link" href="#enquire">Enquire about an event</a>
  </div>
</section>

<section class="me-meet" aria-labelledby="spaces-h">
  {pic('hall-banquet-2', 'me-thumb', '(max-width:760px) 44vw, 18vw', extra=' data-reveal="up"')}
  <div class="me-sp-main" data-spaces tabindex="0" aria-roledescription="carousel" aria-label="Meeting hall photographs">{spaces}
    <div class="me-sp-nav"><button type="button" data-prev aria-label="Previous photo">&larr;</button><span data-count>01 / 0{len(SPACES)}</span><button type="button" data-next aria-label="Next photo">&rarr;</button></div>
  </div>
  <div class="me-meet-text rv">
    {tier('meetings &amp; conferences', '02')}
    <h2 id="spaces-h" class="me-h2">A setting for</h2>
    <ul class="me-list"><li>Conferences</li><li>Training</li><li>Workshops</li><li>Business gatherings</li></ul>
    <p class="me-small">Projector and screen, Wi-Fi and a full set-up in every hall.</p>
  </div>
  {pic('hall-classroom-2', 'me-thumb me-thumb--b', '(max-width:760px) 44vw, 16vw', extra=' data-parallax="0.05"')}
</section>

<section class="me-conf" aria-labelledby="conf-h">
  <div class="me-conf-grid" data-config>
    <div class="me-cf-text">
      {tier('room configurations', '03')}
      <div class="mt2-cf-tabs me-tabs" role="tablist" aria-label="Choose a layout">{conf_tabs}</div>
      <h2 id="conf-h" class="mt2-cf-title me-h2 me-cf-title" aria-live="polite">{CONF[0][1]}</h2>
      <p class="mt2-cf-desc me-p">{CONF[0][3]}</p>
      <p class="me-small">Capacity depends on the hall and is confirmed on enquiry.</p>
      <a class="me-link" href="#enquire" data-setup="{CONF[0][1]}">Enquire about this layout</a>
    </div>
    <div class="me-cf-media">{conf_imgs}</div>
  </div>
</section>

<section class="me-wed" aria-labelledby="wed-h">
  {vert('weddings', 'me-vert--side')}
  <div class="me-wed-media">
    {pic('tent-wedding-setup', 'me-wed-main', '(max-width:760px) 100vw, 58vw', extra=' data-reveal="up"')}
    {pic('garden-party-setup', 'me-wed-side', '(max-width:760px) 50vw, 20vw', extra=' data-reveal="up" data-parallax="0.06"')}
    <p class="me-cap">Under canvas, on the lawn</p>
  </div>
  <div class="me-wed-text rv">
    {tier('weddings', '04')}
    <h2 id="wed-h" class="me-h2">Weddings</h2>
    <p class="me-p">Marquees on the lawn, tables dressed in your colours and a buffet line under canvas. Tell us your date and the team will help plan the day.</p>
    <a class="me-link" href="#enquire">Plan a wedding</a>
  </div>
</section>

<section class="me-rur" aria-labelledby="rur-h">
  <div class="me-rur-text rv">
    {tier('ruracio &amp; ceremonies', '05')}
    <h2 id="rur-h" class="me-h2" data-split="lines">Ruracio and family ceremonies</h2>
    <p class="me-p">Family ceremonies on the open lawn, with marquees, seating and catering arranged around your guests.</p>
  </div>
  {pic('cottages-lawn', 'me-thumb me-rur-thumb', '(max-width:760px) 40vw, 16vw', extra=' data-reveal="up"')}
  {pic('garden-party-balloons', 'me-pano me-pano--r', '(max-width:760px) 100vw, 75vw', extra=' data-reveal="left"')}
</section>

<section class="me-out" aria-labelledby="out-h">
  {pic('building-palms-pool-court', 'me-out-bg', '100vw')}
  <div class="me-out-shade" aria-hidden="true"></div>
  <div class="me-out-in">
    <div class="me-out-text rv">{tier('outdoor celebrations', '06')}<h2 id="out-h" class="me-h2">A garden made for gathering.</h2>
      <p class="me-out-sub">Birthdays and garden parties</p>
      <p class="me-out-p">Some moments deserve a beautiful setting. Beneath the palms, beside the fountain and surrounded by the calm of our gardens, The Breez offers a welcoming setting for birthdays, garden parties and moments worth sharing.</p>
      <a class="me-out-wa" href="{WA}" target="_blank" rel="noopener">{ICON['wa']}WhatsApp</a></div>
    <div class="me-strip" data-live-strip aria-label="Photographs of the garden, changing on their own">{strip}<script type="application/json" data-live-list>{strip_list}</script></div>
  </div>
</section>

<section class="me-cat" aria-labelledby="cat-h">
  {vert('catering', 'me-vert--side me-vert--r')}
  {pic('tent-buffet-line', 'me-cat-a', '(max-width:760px) 100vw, 56vw', extra=' data-reveal="up"')}
  {pic('buffet-samosa-chapati', 'me-thumb me-cat-b', '(max-width:760px) 44vw, 18vw', extra=' data-reveal="up"')}
  {pic('buffet-decor', 'me-thumb me-cat-c', '(max-width:760px) 44vw, 16vw', extra=' data-reveal="up" data-parallax="0.05"')}
  <div class="me-cat-text rv">
    {tier('catering', '07')}
    <h2 id="cat-h" class="me-h2">From tea break to buffet</h2>
    <p class="me-p">Tea breaks, lunch and buffets for meetings, and buffets and packages for weddings and parties. Menus are agreed with the kitchen.</p>
    <p class="me-small">Photographed at The Breez.</p>
  </div>
</section>
{occasions()}
<section class="me-enq" aria-labelledby="enq-h">
  <div class="me-enq-copy rv">
    {tier('enquiry', '09')}
    <h2 id="enq-h" class="me-h2" data-split="lines">Plan your event with us.</h2>
    <p class="me-p">Share your date, guest numbers and layout. Reception replies with availability, set-up options and a quote.</p>
    <ul class="me-contact"><li><span>Call</span><a href="{TEL}">{PHONE_DISPLAY}</a></li><li><span>WhatsApp</span><a href="{WA}" target="_blank" rel="noopener">{PHONE_DISPLAY}</a></li><li><span>Email</span><a href="mailto:{EMAIL}">{EMAIL}</a></li></ul>
  </div>
  <div class="me-enq-form">{event_form()}</div>
</section>

<section class="me-close" aria-labelledby="close-h">
  {pic('hall-gold-cloths', 'me-close-bg', '100vw')}
  <div class="me-close-shade" aria-hidden="true"></div>
  <div class="me-close-in">
    <p class="me-hero-k">10 &middot; The Breez</p>
    <h2 id="close-h" class="me-close-h" data-split="lines">Let&rsquo;s make it memorable.</h2>
    <p>Tell us what you are planning. We would love to help bring your occasion together.</p>
    <div class="me-acts"><a class="me-link me-link--light" href="#enquire">Send an enquiry</a><a class="me-link me-link--light" href="{WA}" target="_blank" rel="noopener">WhatsApp</a></div>
  </div>
</section>'''

# where a photograph leads from the gallery viewer
CAT_LINK = {'rooms': ('rooms.html', 'See the rooms'), 'pools': ('pools.html', 'The pools'), 'dining': ('dining.html', 'Dining'),
            'conference': ('meetings.html', 'Meetings and events'), 'events': ('meetings.html#occasions', 'Plan an event'),
            'gardens': ('meetings.html#occasions', 'Garden events'), 'exterior': ('contact.html#directions', 'Find the hotel'),
            'interiors': ('about.html', 'About the hotel'), 'people': ('about.html', 'About the hotel')}

def gallery():
    cats = ['exterior', 'gardens', 'pools', 'rooms', 'interiors', 'dining', 'conference', 'events', 'people']
    hidden = set(CONTENT.get('gallery', {}).get('hidden', []))   # photographs hidden in the dashboard
    items = [k for c in cats for k, m in IMAGES.items() if m['cat'] == c and k not in hidden]
    for k in items: USED.add(k)
    # the living archive: the same photographs, played as an exhibition in three frames (effects.js, [data-gx])
    tw = twins(items)
    gx_list = json.dumps([{'s': IMAGES[k]['rel'], 'a': ALT.get(k, ''), 'c': IMAGES[k]['cat'], 'g': IMAGES[tw[k]]['rel']} for k in items], ensure_ascii=False).replace('</', '<\\/')
    # the opening twelve, in the homepage mosaic's format: rows of three, column spans 5-3-4, 3-4-5, 4-5-3, 5-3-4
    GX0 = ['building-palms-pool-court', 'room-four-poster-window', 'pool-aerial', 'room-grey-bedding', 'bar-counter-stools', 'buffet-samosa-chapati',
           'poolside-meal-juice', 'room-desk-armchair', 'restaurant-interior-blue', 'courtyard-fountain-gazebos', 'stew-plate', 'gazebo-cypress']
    gx_frames = ''.join(f'<figure class="gx-f" style="--s:{EXP_SPANS[i]}"><img class="on" src="{IMAGES[k]["rel"]}-800.webp" alt="{html.escape(ALT.get(k, ""), quote=True)}" loading="lazy" decoding="async" data-k="{IMAGES[k]["rel"]}"></figure>'
                        for i, k in enumerate(GX0))
    chips = '<button type="button" data-filter="all" aria-pressed="true">All</button>' + ''.join(f'<button type="button" id="{c}" data-filter="{c}" aria-pressed="false">{CAT_LABEL[c]}</button>' for c in cats if any(IMAGES[k]['cat'] == c for k in items))
    LQ = [('pool-garden-view', 'The pool court, beneath the guest wing'), ('hall-banquet-gold', 'A banquet hall dressed in gold'), ('room-grey-bedding', 'A room made up for the night'),
          ('marquee-lawn', 'A marquee raised on the lawn'), ('pool-lawn-view', 'Water, lawn and shade'), ('main-building-facade', 'The main building, under a clear sky')]
    for k, *_ in LQ: USED.add(k)
    lq_imgs = ''.join(f'<img src="{IMAGES[k]["rel"]}-1600.webp" srcset="{IMAGES[k]["rel"]}-800.webp 800w, {IMAGES[k]["rel"]}-1600.webp 1600w" sizes="(max-width:760px) 100vw, 1320px" alt="{html.escape(ALT[k], quote=True)}" width="{IMAGES[k]["w"]}" height="{IMAGES[k]["h"]}" decoding="async"{"" if i == 0 else " loading=lazy"}>' for i, (k, c) in enumerate(LQ))
    lq_caps = ''.join(f'<p data-cap{" class=on" if i == 0 else ""}>{c}</p>' for i, (k, c) in enumerate(LQ))
    # the opening, after the supplied 'Our Work' reference: a heading and a button on one strong colour (the Breez
    # forest green), then two rows of photographs drifting in opposite directions. Each row is written twice so the
    # loop is seamless; the second copy is hidden from assistive tech and opens the same photo in the viewer.
    ROWS = [['pool-aerial', 'restaurant-interior-blue', 'room-four-poster-window', 'tent-wedding-setup', 'entrance-lobby', 'bar-counter-stools', 'hall-banquet-gold', 'kids-pool-umbrellas', 'gazebo-steps'],
            ['building-palms-pool-court', 'poolside-meal-juice', 'lounge-rattan-sofas', 'marquee-lawn', 'pool-lanes', 'garden-party-balloons', 'veranda-corridor', 'roast-meat', 'wing-and-garden']]
    def tile(k, twin):
        a_ = html.escape(ALT[k], quote=True)
        go, gl = CAT_LINK.get(IMAGES[k]['cat'], ('', ''))
        return (f'<a class="gh-t" href="{IMAGES[k]["rel"]}-1600.webp" data-alt="{a_}" data-caption="{a_}" data-link="{go}" data-link-label="{gl}"'
                f'{f" data-twin={chr(34)}{k}{chr(34)} tabindex={chr(34)}-1{chr(34)}" if twin else f" data-k={chr(34)}{k}{chr(34)}"}>{img(k, "(max-width:760px) 44vw, 20vw", alt="" if twin else None)}</a>')
    rows = ''.join(f'<div class="gh-row gh-row--{d}"><div class="gh-track">{"".join(tile(k, False) for k in r)}<span class="gh-copy" aria-hidden="true">{"".join(tile(k, True) for k in r)}</span></div></div>'
                   for d, r in zip('lr', ROWS))
    # the garden, after the supplied curved-gallery reference: a centred heading over photographs standing on the
    # inside of a curve, drifting slowly round; drag, swipe or the arrow keys move it (effects.js, [data-curve])
    GARDEN = ['cottage-courtyard-swing', 'gazebo-cypress', 'fountain-lawn-swing', 'gazebo-flowerbeds', 'walkway-cottages', 'courtyard-fountain-gazebos', 'cypress-cottage',
              'gazebo-garden', 'courtyard-lawn-fountain', 'garden-gazebo-roof', 'fountain-seating', 'gazebo-cypress-2', 'cottages-lawn', 'courtyard-fountain-tent']
    curve = ''.join(f'<figure class="gc-card">{img(k, "(max-width:760px) 56vw, 22vw")}</figure>' for k in GARDEN)
    return f'''<section class="gh" aria-labelledby="gal-h1">
  <div class="gh-head">
    <div class="gh-crumb">{crumb('Gallery')}</div>
    <div class="gh-title"><span class="gh-k"><i class="ch-n">06</i><span class="ch-d" aria-hidden="true">&mdash;</span>The Breez, in moments</span><h1 class="gh-h" id="gal-h1"><span>The art of</span> <em>being here.</em><span class="sr-only"> The Breez Hotel gallery</span></h1><p class="gh-sub">A collection of moments from the rooms, gardens, poolside afternoons, dining and celebrations that make The Breez.</p></div>
    <a class="gh-btn" href="#arc-h">Explore the collection <span aria-hidden="true">&rarr;</span></a>
  </div>
  <div class="gh-rows" data-lightbox>{rows}</div>
</section>

<section class="lq" data-liquid tabindex="0" aria-roledescription="carousel" aria-labelledby="lq-h">
  <div class="wrap">
    <div class="lq-head"><div><span class="hx-k hx-k--light ch-k"><i class="ch-n">06.1</i><span class="ch-d" aria-hidden="true">&mdash;</span>In sequence</span><h2 id="lq-h" data-split="words">Six moments at The Breez</h2></div><p style="max-width:34ch;color:#CFC6B6;margin:0">Use the arrows, swipe, or the arrow keys.</p></div>
    <div class="lq-stage">{lq_imgs}</div>
    <div class="lq-foot"><div class="lq-caps" aria-live="polite">{lq_caps}</div><div class="sl-ctl"><span class="sl-count" data-count>01 / 06</span><button type="button" data-prev aria-label="Previous moment">←</button><button type="button" data-next aria-label="Next moment">→</button></div></div>
    <div class="lq-prog"><i data-bar></i></div>
  </div>
</section>

<section class="gc" aria-labelledby="col-h">
  <div class="gc-head"><span class="gc-k ch-k"><i class="ch-n">06.2</i><span class="ch-d" aria-hidden="true">&mdash;</span>The garden</span><h2 id="col-h" class="gc-h">Gazebos, cypress and a fountain.</h2><p class="gc-sub">Between the guest wings, a lawn for slow afternoons and garden parties.</p></div>
  <div class="gc-view" data-curve tabindex="0" aria-roledescription="carousel" aria-label="Garden photographs. Drag, swipe or use the arrow keys."><div class="gc-ring">{curve}</div></div>
</section>

<section class="sec" aria-labelledby="arc-h">
  <div class="wrap">
    <div class="archive-head"><div><span class="hx-k ch-k"><i class="ch-n">06.3</i><span class="ch-d" aria-hidden="true">&mdash;</span>The archive</span><h2 id="arc-h">Every photograph</h2></div><div class="chips" data-filters="grid" role="group" aria-label="Filter photographs">{chips}</div></div>
    <div class="gx" id="grid" data-gx aria-roledescription="carousel" aria-label="Photographs of The Breez, changing on their own"><div class="gx-in">{gx_frames}</div><script type="application/json" data-gx-list>{gx_list}</script></div>
  </div>
</section>'''

def contact():
    return f'''<section class="hx-contact" aria-labelledby="ct-h1">
  <div class="hx-contact-text">
    <div>{crumb('Contact')}<span class="hx-k hx-a1">07 · Your way to The Breez</span><h1 class="hx-title" id="ct-h1" data-split="words">Find us in Busia.</h1></div>
    <ul class="hx-loc" data-stagger>
      <li><span>Address</span><b>Kisumu–Busia Road, Busia, Kenya</b></li>
      <li><span>Call</span><b><a href="{TEL}">{PHONE_DISPLAY}</a></b></li>
      <li><span>WhatsApp</span><b><a href="{WA}" target="_blank" rel="noopener">{PHONE_DISPLAY}</a></b></li>
      <li><span>Email</span><b><a href="mailto:{EMAIL}">{EMAIL}</a></b></li>
    </ul>
    <div class="hx-actions hx-a4"><a class="btn btn--wa" href="{WA}" target="_blank" rel="noopener">{ICON['wa']} WhatsApp</a><a class="btn btn--solid" href="{TEL}">{ICON['phone']} Call</a><a class="btn" href="{MAP_LINK}" target="_blank" rel="noopener">Directions</a></div>
  </div>
  <div class="hx-contact-media">
    {hx('entrance-gate', 'main', '(max-width:760px) 100vw, 50vw', eager=True)}
    <div class="detail"><figure class="hx-ph mask-circle ring" style="margin:0;height:100%">{img('sign-the-breeze-hotel-karibu', '230px')}</figure></div>
    <span class="cap">The gate on the Kisumu–Busia Road</span>
  </div>
</section>
{pathways('help-h', 'How can we help?', 'The quickest way <em>to the right answer.</em>', [
    ('book.html', 'Book a room', 'Send your dates and room; reception confirms the rate'),
    (wa('Hello, The Breez. I have a question.'), 'A general question', 'WhatsApp reception and get a reply'),
    ('meetings.html#enquire', 'Plan an event', 'Weddings, birthdays, conferences and catering'),
    (wa('Hello, The Breez. I would like a rate for a group booking of 5 rooms or more.'), 'Groups and long stays', 'Ask for a group rate'),
    ('#directions', 'Directions', 'Kisumu&ndash;Busia Road, with secure parking'),
    (TEL, 'Call reception', PHONE_DISPLAY),
    ('mailto:' + EMAIL, 'Email', EMAIL),
    ('faq.html', 'Questions and answers', 'Check-out, Wi-Fi, parking, pools and more'),
], tone='stone')}
<section class="ct-map" aria-label="Map"><iframe src="{MAP_EMBED}" title="Map showing The Breez Hotel in Busia" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></section>
<section class="sec sec--stone" id="directions" aria-labelledby="dir-h">
  <div class="wrap">
    {head('Getting here', '<span id="dir-h">Directions</span>', f'<a class="link" href="{MAP_LINK}" target="_blank" rel="noopener">Open in Google Maps</a>')}
    <div class="dirs rv">
      <div><h3>By road</h3><p>The hotel is on the Kisumu–Busia Road in Busia town. Look for the stone sign and gate.</p></div>
      <div><h3>Arriving</h3><p>Drive through the gate to secure parking. Reception is in the main building.</p></div>
      <div><h3>Need help?</h3><p>Send your location on WhatsApp and reception will guide you in. Common questions are answered on the <a href="faq.html">Questions</a> page.</p></div>
    </div>
  </div>
</section>
<section class="sec" aria-labelledby="msg-h">
  <div class="wrap" style="max-width:880px">
    <div class="form-panel">
      <div><span class="label">Message</span><h2 id="msg-h">Send us a message</h2></div>
      <form class="form-grid" data-form="contact" novalidate>
        <label class="field" data-label="Name">Your name<input type="text" name="name" autocomplete="name" required></label>
        <label class="field" data-label="Phone">Phone<input type="tel" name="phone" autocomplete="tel" required></label>
        <label class="field full" data-label="Email">Email<input type="email" name="email" autocomplete="email"></label>
        <label class="field full" data-label="Message">Message<textarea name="message" required></textarea></label>
        <fieldset class="field full" style="border:0;padding:0;margin:0"><legend>Send by</legend><div class="btn-row" style="text-transform:none;letter-spacing:0;font-weight:400"><label><input type="radio" name="channel" value="whatsapp" checked> WhatsApp</label><label><input type="radio" name="channel" value="email"> Email</label></div></fieldset>
        <div class="full"><button class="btn btn--solid" type="submit">Send message</button></div>
        <p class="note full">{PRIVACY}</p>
      </form>
      {status_box()}
    </div>
  </div>
</section>'''

def _times_answer():
    ci, co = POL('checkin'), POL('checkout')
    a = (f'Check-out is {co["value"][0].lower() + co["value"][1:]}, as listed. ' if shown(co) else '')
    a += (f'Check-in is {ci["value"][0].lower() + ci["value"][1:]}. ' if shown(ci) else
          f'Reception confirms the check-in time when you book, or <a href="{wa("Hello, The Breez. " + ci["ask"])}" target="_blank" rel="noopener">ask on WhatsApp</a>.')
    return a.strip()

# Answers use only facts the site already states; anything the hotel has not confirmed (times, prices, policies)
# is answered by pointing to reception rather than guessed. See docs/HOTEL_INFORMATION_TO_CONFIRM.md.
FAQ = [
    ('booking', 'Booking', [
        ('How do I book a room?',
         'Send your dates on the <a href="book.html">Book a stay</a> page, WhatsApp <a href="{WA}" target="_blank" rel="noopener">{PHONE}</a> or call reception. Reception replies with availability and the rate for your dates.'),
        ('Is my booking confirmed when I send the form?',
         'No. The form sends a request to reception. Your room is booked only when reception confirms it by reply.'),
        ('What are your room rates?',
         'Rates depend on the room and your dates. Reception gives the current rate when they reply to your request.'),
        ('How do I pay, and can I cancel?',
         'Nothing is charged on this website. Reception explains payment and cancellation terms when they confirm your stay.'),
        ('What are the check-in and check-out times?',
         _times_answer()),
    ]),
    ('rooms', 'Rooms', [
        ('What rooms do you have?',
         'Four categories: Standard Single, Double, Deluxe and King. Compare them on the <a href="rooms.html">Rooms</a> page.'),
        ('Is breakfast included?',
         'Breakfast is listed as included with our rooms. Reception confirms what your rate includes when they reply.'),
        ('Is there Wi-Fi?', 'Yes. Free Wi-Fi is available throughout the building.'),
        ('Is there parking?', 'Yes. Secure parking is on site, inside the gate.'),
        ('Is reception open at night?', 'Yes. Reception is open 24 hours, as listed on our booking-platform pages.'),
        ('Is there laundry or room service?', 'Laundry and dry cleaning are available, and so is room service, as listed. '
         f'<a href="{wa("Hello, The Breez. Do you offer laundry, and what does it cost?")}" target="_blank" rel="noopener">Ask about laundry charges</a>.'),
    ]),
    ('pools', 'Pools &amp; families', [
        ('Is there a pool for children?',
         'Yes. A kids&rsquo; pool sits beside the main pool. Children should be supervised by an adult.'),
        ('Can I visit the pool without staying?',
         f'<a href="{wa("Hello, The Breez. Can day visitors use the pool, and what is the charge?")}" target="_blank" rel="noopener">Ask on WhatsApp</a> about day visits, pool hours and any charges. See the <a href="pools.html">Pools</a> page.'),
    ]),
    ('dining', 'Dining', [
        ('Is there a restaurant?',
         'Yes. There is a restaurant, a bar and poolside service. Menus and opening hours come from the kitchen: '
         f'<a href="{wa("Hello, The Breez. What is on the menu today, and what are the restaurant hours?")}" target="_blank" rel="noopener">ask for today&rsquo;s menu on WhatsApp</a>. See <a href="dining.html">Dining</a>.'),
        ('Can you cater for a group or an event?',
         'Yes. Catering for meetings and celebrations is arranged with the team. <a href="meetings.html#enquire">Send an event enquiry</a>.'),
    ]),
    ('events', 'Meetings &amp; events', [
        ('Can I hold a meeting or conference?',
         'Yes. Meeting halls have a projector and screen and Wi-Fi. Send your date and expected numbers through the <a href="meetings.html#enquire">event enquiry</a> and reception replies with a quotation.'),
        ('Do you host weddings and celebrations?',
         'Yes. The lawns, gazebos and marquees host weddings, ruracio, birthdays and garden parties. Set-up and catering are arranged with the team. <a href="meetings.html#occasions">Choose your occasion</a> and ask for a quotation.'),
    ]),
    ('location', 'Finding us', [
        ('Where is the hotel?',
         'On the Kisumu&ndash;Busia Road in Busia town, near the Uganda border. <a href="{MAP}" target="_blank" rel="noopener">Open directions in Google Maps</a>.'),
        ('How do I contact reception?',
         'Call or WhatsApp <a href="{TEL}">{PHONE}</a>, or email <a href="mailto:{EMAIL}">{EMAIL}</a>.'),
    ]),
]

def _faq_fill(s):
    return s.replace('{WA}', WA).replace('{TEL}', TEL).replace('{PHONE}', PHONE_DISPLAY).replace('{EMAIL}', EMAIL).replace('{MAP}', MAP_LINK)

def faq_jsonld():
    strip = lambda s: _re.sub(r'<[^>]+>', '', html.unescape(_faq_fill(s)))
    d = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for _, _, qs in FAQ for q, a in qs]}
    return f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>'

def faq():
    index = ''.join(f'<li><a href="#faq-{k}">{t}</a></li>' for k, t, _ in FAQ)
    groups = ''.join(
        f'<section class="faq-g" id="faq-{k}" aria-labelledby="faq-{k}-h"><h2 class="faq-gh" id="faq-{k}-h">{t}</h2>'
        + ''.join(f'<details class="faq-q"><summary>{q}</summary><p>{_faq_fill(a)}</p></details>' for q, a in qs)
        + '</section>' for k, t, qs in FAQ)
    return f'''<section class="page-hero faq-hero"><div class="wrap">{crumb('Questions')}<span class="label">Before you arrive</span><h1 class="h-xl">Questions, <em>answered.</em></h1><p class="lead">The things guests ask most. For anything else, reception is a WhatsApp away.</p></div></section>
<section class="sec faq" style="padding-top:0">
  <div class="wrap faq-grid">
    <nav class="faq-nav" aria-label="Question topics"><ul>{index}</ul>
      <div class="faq-ask"><p>Still wondering?</p><a class="btn btn--wa" href="{WA}" target="_blank" rel="noopener">{ICON['wa']} Ask on WhatsApp</a><a class="btn" href="{TEL}">{ICON['phone']} Call reception</a></div></nav>
    <div class="faq-list">{groups}</div>
  </div>
</section>'''

def book():
    opts =''.join(f'<option>{v["Room"]}</option>' for v in ROOMS.values())
    return f'''<section class="bk">
  <div class="bk-side">{ph('pool-terrace-kids-pool', '', '(max-width:1100px) 100vw, 45vw', eager=True)}<span class="hx-v" aria-hidden="true">Request · not a confirmed booking</span><div><span class="hx-k hx-k--light">08 · Book a stay</span><h1>Request your dates</h1><p>Send your request straight to reception. They reply with availability and the rate for your room.</p></div></div>
  <div class="bk-form">
    <ol class="steps"><li data-n="1">Your stay</li><li data-n="2">Your details</li><li data-n="3">Send</li></ol>
    <form class="form-grid" data-form="booking" novalidate>
      <label class="field" data-label="Check-in">Check-in<input type="date" name="checkin" required></label>
      <label class="field" data-label="Check-out">Check-out<input type="date" name="checkout" required></label>
      <label class="field" data-label="Guests">Guests<select name="guests"><option>1 adult</option><option selected>2 adults</option><option>3 adults</option><option>4+ adults</option></select></label>
      <label class="field" data-label="Children">Children<select name="children"><option>0</option><option>1</option><option>2</option><option>3+</option></select></label>
      <label class="field full" data-label="Room">Room<select name="room" required><option value="">Choose a room…</option>{opts}<option>Not sure — please advise</option></select></label>
      <div class="summary full" aria-live="polite"><div><span class="label">Arrive</span><b data-show="checkin">—</b></div><div><span class="label">Leave</span><b data-show="checkout">—</b></div><div><span class="label">Stay</span><b data-nights>—</b></div></div>
      <label class="field" data-label="Name">Full name<input type="text" name="name" autocomplete="name" required></label>
      <label class="field" data-label="Phone">Phone<input type="tel" name="phone" autocomplete="tel" required></label>
      <label class="field full" data-label="Email">Email<input type="email" name="email" autocomplete="email"></label>
      <label class="field full" data-label="Requests">Special requests<textarea name="requests" placeholder="Arrival time, extra bed, airport or bus pick-up…"></textarea></label>
      <fieldset class="field full" style="border:0;padding:0;margin:0"><legend>Send by</legend><div class="btn-row" style="text-transform:none;letter-spacing:0;font-weight:400"><label><input type="radio" name="channel" value="whatsapp" checked> WhatsApp (fastest)</label><label><input type="radio" name="channel" value="email"> Email</label></div></fieldset>
      <div class="full"><button class="btn btn--book btn--framed" type="submit">Send booking request</button></div>
      <p class="note full">This is a request, not a confirmed booking. Availability is not shown live online. Nothing is charged here. Reception confirms by reply. {PRIVACY} <a href="faq.html#faq-booking">Booking questions</a></p>
    </form>
    {status_box()}
  </div>
</section>'''

def credits():
    rows = ''.join(f'<tr><td>{ALT[k]}</td><td>{STOCK[k][0]}</td><td><a href="{LICENSES[STOCK[k][1]]}" target="_blank" rel="noopener">{STOCK[k][1]} License</a></td></tr>' for k in sorted(USED) if IMAGES[k]['stock'])
    return f'''<section class="page-hero"><div class="wrap" style="max-width:960px"><nav class="crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><span>Credits</span></nav><h1 class="h-xl">Photo credits</h1><p class="lead" style="margin-top:16px">Photographs of the hotel, its rooms, pools, gardens, food, halls, events and team are by The Breez Hotel and used with permission.</p></div></section>
<section class="sec credits" style="padding-top:0"><div class="wrap" style="max-width:960px"><h2 class="h-m" style="margin-bottom:16px">Stock photography</h2><p class="muted">These photographs are from Unsplash and Pexels. They are not of The Breez Hotel, and the people in them are not hotel guests. Each is credited where it appears.</p><table><thead><tr><th>Photo</th><th>Photographer</th><th>Licence</th></tr></thead><tbody>{rows}</tbody></table><p class="small" style="margin-top:24px">Typefaces: Cormorant Garamond, Karla, Bodoni Moda, Old Standard TT, Jost and Mrs Saint Delafield (SIL Open Font License), served by Google Fonts. Map © Google.</p></div></section>'''

def notfound():
    return f'''<section class="sec"><div class="wrap closing"><span class="label">404</span><h1 class="h-xl">This page has wandered off.</h1><p class="lead">The page you were looking for is not here. Try the home page or ask us on WhatsApp.</p><div class="btn-row" style="justify-content:center"><a class="btn btn--solid" href="index.html">Home</a><a class="btn btn--wa" href="{WA}" target="_blank" rel="noopener">WhatsApp</a></div></div></section>'''

# ---------------------------------------------------------------------------- assets
def og_image():
    src = ROOT / 'assets/images/breez/exterior/building-palms-pool-court-1600.webp'
    im = ImageOps.fit(Image.open(src).convert('RGB'), (1200, 630), centering=(.5, .45))
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(630): d.line([(0, y), (1200, y)], fill=(20, 16, 12, int(max(0, (y - 230)) / 400 * 190)))
    im = Image.alpha_composite(im.convert('RGBA'), ov)
    d = ImageDraw.Draw(im)
    def font(names, size):
        for n in names:
            try: return ImageFont.truetype(n, size)
            except OSError: pass
        return ImageFont.load_default()
    serif = font(['/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'], 104)
    sans = font(['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'], 24)
    d.rectangle([18, 18, 1181, 611], outline=(246, 241, 231, 200), width=2)
    d.text((64, 430), 'The Breez Hotel', font=serif, fill=(255, 255, 255))
    d.text((68, 556), 'POOLS · GARDENS · MEETINGS · BUSIA, KENYA', font=sans, fill=(233, 207, 164))
    im.convert('RGB').save(OUT / 'images/og-image.jpg', quality=84)
    # apple touch icon
    t = Image.new('RGB', (180, 180), (32, 57, 43)); dt = ImageDraw.Draw(t)
    dt.text((90, 92), 'B', font=font(['/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'], 120), fill=(246, 241, 231), anchor='mm')
    t.save(OUT / 'images/apple-touch-icon.png')

FAVICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#20392B"/><rect x="5" y="5" width="54" height="54" rx="8" fill="none" stroke="#B7772A" stroke-width="2"/><text x="32" y="45" text-anchor="middle" font-family="Georgia,serif" font-size="38" fill="#F6F1E7">B</text></svg>'

HTACCESS = r'''# The Breez Hotel - cPanel (Apache/LiteSpeed). Generated by tools/build_site.py; edit there, not here.
Options -Indexes
# deploy check-list, not a page
<Files "MANIFEST.sha256">
  Require all denied
</Files>
DirectoryIndex index.html
ErrorDocument 404 /404.html

RewriteEngine On
RewriteCond %{HTTPS} !=on
RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]

<IfModule mod_headers.c>
  Header always set X-Content-Type-Options "nosniff"
  Header always set X-Frame-Options "SAMEORIGIN"
  Header always set Referrer-Policy "strict-origin-when-cross-origin"
  Header always set Permissions-Policy "camera=(), microphone=(), geolocation=()"
  Header always set Strict-Transport-Security "max-age=31536000"
  # only this site's own scripts; fonts from Google Fonts; the map embed. style-src allows inline style attributes
  Header always set Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: blob:; connect-src 'self'; frame-src https://maps.google.com https://www.google.com; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'self'; upgrade-insecure-requests"
  # keep out of search results until the hotel's permanent domain is confirmed
  Header always set X-Robots-Tag "noindex, nofollow"
</IfModule>

<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresDefault "access plus 1 hour"
  ExpiresByType text/html "access plus 0 seconds"
  # CSS and JS URLs carry a content hash (?v=...), so they can be cached for a year
  ExpiresByType text/css "access plus 1 year"
  ExpiresByType application/javascript "access plus 1 year"
  ExpiresByType text/javascript "access plus 1 year"
  ExpiresByType image/webp "access plus 30 days"
  ExpiresByType image/jpeg "access plus 30 days"
  ExpiresByType image/png "access plus 30 days"
  ExpiresByType image/svg+xml "access plus 30 days"
</IfModule>

<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css application/javascript text/javascript image/svg+xml application/xml text/xml text/plain
</IfModule>
'''

def api_config():
    """Settings for src/api/enquiry.php. Sending stays off unless BREEZ_MAIL_ENABLED=1, so no build emails the hotel
    until the owner has confirmed the inbox. Nothing here is secret; the salt only blurs visitor addresses in
    rate-limit file names and changes with every build."""
    enabled = os.environ.get('BREEZ_MAIL_ENABLED') == '1'
    host = BASE_URL.split('/')[2]
    return f'''<?php
// Generated by tools/build_site.py. To switch sending on or off, rebuild with BREEZ_MAIL_ENABLED=1, or edit 'enabled' here.
return [
    'enabled' => {'true' if enabled else 'false'},
    'to'      => '{EMAIL}',
    'from'    => 'website@{host}',
    'salt'    => '{_hl.sha256(os.urandom(16)).hexdigest()[:16]}',
];
'''

def manage():
    """/manage/: the content dashboard (a demonstration; see docs/CONTENT_MANAGEMENT.md). Never linked from the site.
    Static files, plus the content it edits and the list of photographs the build published."""
    d = OUT / 'manage'; d.mkdir()
    for name in ('index.html', 'manage.css', 'manage.js', '.htaccess'): (d / name).write_bytes(_lf('src/manage/' + name))
    (d / 'site.json').write_bytes(_lf('content/site.json'))
    photos = [{'k': k, 'rel': m['rel'], 'cat': m['cat'], 'alt': ALT.get(k, ''), 'stock': m['stock']}
              for k, m in sorted(IMAGES.items(), key=lambda x: (x[1]['cat'], x[0])) if k in USED]
    (d / 'photos.json').write_text(json.dumps(photos, ensure_ascii=False), encoding='utf-8')

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT / 'assets').mkdir(parents=True); (OUT / 'images').mkdir()
    scan()
    for name, src in _SRC.items(): (OUT / 'assets' / name).write_bytes(_lf(src))
    if TARGET != 'cpanel':   # the design lab is a development page: GitHub Pages preview only
        (OUT / 'lab').mkdir(exist_ok=True); (OUT / 'lab/index.html').write_bytes(_lf('src/lab.html'))
    pages = [
        ('index', 'The Breez Hotel · Pools, gardens and rooms in Busia, Kenya', 'A garden hotel on the Kisumu–Busia Road in Busia, Kenya, with rooms, two pools, a restaurant and bar, meeting halls and lawns for weddings and events.', home),
        ('about', 'About the hotel', 'The Breez Hotel: a garden hotel on the Kisumu–Busia Road in Busia town, with guest rooms, two pools, a restaurant and pool bar, meeting and banquet halls, and lawns for events.', about),
        ('rooms', 'Rooms & stays', 'Standard Single, Double, Deluxe and King rooms at The Breez Hotel, Busia. Compare listed features and request your dates.', rooms),
        ('pools', 'Pools', 'The main pool and kids’ pool at The Breez Hotel, Busia, with loungers, umbrellas and poolside food and drinks.', pools),
        ('dining', 'Restaurant & bar', 'Restaurant, bar and poolside dining at The Breez Hotel, Busia. Breakfast with stays, Kenyan and international food, and event catering.', dining),
        ('meetings', 'Meetings & events', 'Meeting halls with projector and Wi-Fi, and lawns and marquees for weddings, ruracio and garden parties at The Breez Hotel, Busia.', meetings),
        ('gallery', 'Gallery', 'Photographs of The Breez Hotel in Busia: the building, gardens, pools, rooms, food, halls and events.', gallery),
        ('contact', 'Contact & directions', 'Call or WhatsApp The Breez Hotel on 0707 461 665, email thebreezhotel@gmail.com, or find us on the Kisumu–Busia Road, Busia.', contact),
        ('faq', 'Questions', 'Answers to common questions about booking, rooms, breakfast, Wi-Fi, parking, the pools, dining, events and finding The Breez Hotel in Busia.', faq),
        ('book', 'Book a stay', 'Request a room at The Breez Hotel, Busia. Choose dates, guests and room, then send your request to reception by WhatsApp or email.', book),
    ]
    for slug, t, d, fn in pages: page(slug, t, d, fn())
    page('credits', 'Photo credits', 'Photo credits and licences for The Breez Hotel website.', credits())
    page('404', 'Page not found', 'This page could not be found.', notfound())
    # copy all images used anywhere
    for k in USED:
        m = IMAGES[k]
        for w in (800, 1600, 2400):
            s = ROOT / ('assets/' + m['rel'] + f'-{w}.webp'); dst = OUT / (m['rel'] + f'-{w}.webp')
            if w == 2400 and not s.exists(): continue
            dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy(s, dst)
    shutil.copytree(ROOT / 'assets/images/botanical', OUT / 'images/botanical')
    shutil.copytree(ROOT / 'assets/images/rooms-art', OUT / 'images/rooms-art')   # original drawings, tools/make_rooms_art.py   # original renders, tools/make_botanical.py
    og_image()
    (OUT / 'favicon.svg').write_text(FAVICON)
    (OUT / '.nojekyll').write_text('')
    if TARGET == 'cpanel':
        (OUT / 'robots.txt').write_text('User-agent: *\nDisallow: /\n')
        (OUT / '.htaccess').write_text(HTACCESS, newline='\n')
        (OUT / 'api').mkdir()
        for name in ('enquiry.php', '.htaccess'): (OUT / 'api' / name).write_bytes(_lf('src/api/' + name))
        (OUT / 'api/config.php').write_text(api_config(), newline='\n')
        manage()
    else:
        (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /lab/\nSitemap: {BASE_URL}sitemap.xml\n')
    urls = ''.join(f'<url><loc>{BASE_URL}{"" if s == "index" else s + ".html"}</loc><lastmod>{TODAY}</lastmod></url>' for s, *_ in pages + [('credits',)])
    (OUT / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    hotel = sum(1 for k in USED if not IMAGES[k]['stock']); stock = sum(1 for k in USED if IMAGES[k]['stock'])
    print(f'Built {len(pages) + 2} pages · {hotel} hotel photos · {stock} stock photos · {hotel / (hotel + stock):.0%} hotel')

if __name__ == '__main__':
    main()
