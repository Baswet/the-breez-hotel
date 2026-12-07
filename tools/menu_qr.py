"""QR codes and printable cards for the Breez menu.

    python tools/menu_qr.py                                   # public menu QR + cards
    python tools/menu_qr.py --local-url http://192.168.1.20/menu/   # also the hotel Wi-Fi card (use the server's real address)

Writes build/menu-print/:
  breez-menu-qr.svg / .png        the QR code alone (dark brown on cream, high contrast, quiet zone kept)
  breez-menu-card.pdf             one A6 table card (105 x 148 mm)
  breez-menu-cards-A4.pdf         four A6 cards on one A4 sheet, with cut marks
  breez-menu-card.html            the card as a web page (for checking)
  (with --local-url) breez-menu-wifi-card.pdf and breez-menu-wifi-qr.png
"""
import pathlib, sys
import segno

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import brand_marks as BM  # noqa: E402

OUT = ROOT / 'build' / 'menu-print'
PUBLIC = 'https://breez.germaineinstitute.ac.ke/menu/'
DARK, LIGHT = '#24140a', '#f6efe2'
FONTS = (ROOT / 'src' / 'menu' / 'fonts').as_uri()


def qr_svg(url):
    q = segno.make(url, error='q')            # 25 % recovery: still scans when a card is scuffed
    return q, q.svg_inline(dark=DARK, light=LIGHT, border=3, scale=1, omitsize=True)


def card(url, title, lead, foot, note):
    q, svg = qr_svg(url)
    pretty = url.replace('https://', '').replace('http://', '').rstrip('/')
    return f'''<div class="card">
  <div class="frame"></div>
  <div class="brand">{BM.pavilion('emb')}<p class="n">The Breez</p><p class="s"><i></i>Restaurant · Busia<i></i></p></div>
  <p class="script">{title}</p>
  <p class="lead">{lead}</p>
  <div class="qr">{svg}</div>
  <p class="url">{pretty}</p>
  <p class="note">{note}</p>
  <p class="foot">{foot}</p>
</div>'''


CSS = f'''
@font-face{{font-family:'Cormorant Garamond';src:url({FONTS}/cormorant-garamond-500.woff2) format('woff2');font-weight:500 600}}
@font-face{{font-family:'Great Vibes';src:url({FONTS}/great-vibes-400.woff2) format('woff2')}}
@font-face{{font-family:'Jost';src:url({FONTS}/jost-400.woff2) format('woff2');font-weight:400 500}}
@page{{margin:0}}
*{{box-sizing:border-box}}
body{{margin:0;background:#fff}}
.card{{position:relative;width:105mm;height:148mm;overflow:hidden;text-align:center;color:#f3e9d8;font-family:Jost,sans-serif;
  background:radial-gradient(120% 70% at 50% 0%,#3d2817,#160f0a 70%);-webkit-print-color-adjust:exact;print-color-adjust:exact;padding:9mm 9mm 0}}
.frame{{position:absolute;inset:4mm;border:.3mm solid rgba(214,174,123,.6);border-radius:1mm}}
.frame::after{{content:"";position:absolute;inset:1.2mm;border:.15mm solid rgba(214,174,123,.3)}}
.emb{{width:10mm;height:12mm;color:#d6ae7b;display:block;margin:0 auto 2mm}}
.n{{margin:0;font:600 15pt/1 'Cormorant Garamond',serif;letter-spacing:.3em;padding-left:.3em;text-transform:uppercase;color:#d6ae7b}}
.s{{display:flex;justify-content:center;align-items:center;gap:2.5mm;margin:1.6mm 0 0;font:500 5.6pt/1 Jost;letter-spacing:.32em;text-transform:uppercase;color:#c9b79e}}
.s i{{width:8mm;height:.2mm;background:rgba(214,174,123,.5)}}
.script{{margin:5mm 0 0;font:400 25pt/1 'Great Vibes',cursive;color:#e9c995}}
.lead{{margin:1.8mm 0 0;font:500 6.6pt/1.4 Jost;letter-spacing:.24em;text-transform:uppercase}}
.qr{{width:46mm;margin:4.5mm auto 0;padding:1.6mm;background:{LIGHT};border-radius:1.4mm;box-shadow:0 0 0 .35mm #d6ae7b}}
.qr svg{{display:block;width:100%;height:auto}}
.url{{margin:2.6mm 0 0;font:500 7.2pt/1 Jost;letter-spacing:.04em;color:#e9c995}}
.note{{margin:2.4mm auto 0;max-width:72mm;font:400 6.4pt/1.45 Jost;color:#c9b79e}}
.foot{{position:absolute;left:0;right:0;bottom:8mm;margin:0;font:500 5.4pt/1 Jost;letter-spacing:.4em;text-transform:uppercase;color:#a99780}}
.sheet{{display:grid;grid-template-columns:105mm 105mm;grid-template-rows:148mm 148mm;width:210mm;height:296mm;position:relative}}
.cut{{position:absolute;background:#999}}
'''


def pdf(html_doc, path, a4=False):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        pg.set_content(html_doc, wait_until='load'); pg.wait_for_timeout(400)
        pg.pdf(path=str(path), width='210mm' if a4 else '105mm', height='297mm' if a4 else '148mm', print_background=True)
        b.close()


def png_of(url, path):
    q, _ = qr_svg(url)
    q.save(str(path), kind='png', scale=24, border=3, dark=DARK, light=LIGHT)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    q, _ = qr_svg(PUBLIC)
    q.save(str(OUT / 'breez-menu-qr.svg'), dark=DARK, light=LIGHT, border=3, scale=10)
    png_of(PUBLIC, OUT / 'breez-menu-qr.png')
    one = card(PUBLIC, 'Our menu', 'Scan with your phone camera',
               'Breakfast · Lunch · Dinner',
               'Opens The Breez menu: photographs, prices and your own order list. After the first visit it also opens without internet.')
    doc = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{one}</body></html>'
    (OUT / 'breez-menu-card.html').write_text(doc, encoding='utf-8')
    pdf(doc, OUT / 'breez-menu-card.pdf')
    cuts = ('<span class="cut" style="left:105mm;top:0;width:.1mm;height:4mm"></span><span class="cut" style="left:105mm;bottom:0;width:.1mm;height:4mm"></span>'
            '<span class="cut" style="top:148mm;left:0;height:.1mm;width:4mm"></span><span class="cut" style="top:148mm;right:0;height:.1mm;width:4mm"></span>')
    sheet = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="sheet">{one * 4}{cuts}</div></body></html>'
    pdf(sheet, OUT / 'breez-menu-cards-A4.pdf', a4=True)
    if '--local-url' in sys.argv:
        local = sys.argv[sys.argv.index('--local-url') + 1]
        png_of(local, OUT / 'breez-menu-wifi-qr.png')
        wifi = card(local, 'No internet?', 'Join the hotel Wi-Fi, then scan',
                    'The Breez · Hotel Wi-Fi menu',
                    'This code opens the menu from the hotel’s own server, so it works on the hotel Wi-Fi even when the internet is down.')
        pdf(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{wifi}</body></html>', OUT / 'breez-menu-wifi-card.pdf')
    print('written:', ', '.join(sorted(p.name for p in OUT.iterdir())))


if __name__ == '__main__':
    main()
