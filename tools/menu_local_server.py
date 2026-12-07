"""Serve the Breez menu on the hotel Wi-Fi, with no internet needed.

On the always-on hotel computer (Windows, Linux or a Raspberry Pi with Python 3):

    python tools/build_menu.py --local            # builds build/menu-local/menu/
    python tools/menu_local_server.py             # serves it on port 80 (try --port 8080 if 80 is taken)

Then guests on the hotel Wi-Fi open http://<this computer's address>/menu/ (the script prints it).
Print the matching QR card with:
    python tools/menu_qr.py --local-url http://<address>/menu/

Only static files are served: no orders, no logins, nothing is written to disk.
Uses only the Python standard library.
"""
import argparse, functools, http.server, pathlib, socket

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / 'build' / 'menu-local'


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      '.webp': 'image/webp', '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json',
                      '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml'}

    def do_GET(self):
        if self.path in ('/', '/index.html', '/menu'):
            self.send_response(302); self.send_header('Location', '/menu/'); self.end_headers(); return
        if not self.path.startswith('/menu/'):
            self.send_error(404); return
        super().do_GET()

    def do_HEAD(self):
        self.do_GET()

    def end_headers(self):
        p = self.path.split('?')[0]
        if p.endswith('/') or p.endswith('.html'):
            self.send_header('Cache-Control', 'no-cache')        # a changed menu shows on the next visit
        else:
            self.send_header('Cache-Control', 'public, max-age=86400')
        self.send_header('X-Content-Type-Options', 'nosniff')
        super().end_headers()

    def list_directory(self, path):
        self.send_error(404); return None


def addresses():
    """The address the Wi-Fi/LAN route uses comes first; virtual adapters (WSL, VPN) follow."""
    first, ips = [], set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(('10.255.255.255', 1)); first.append(s.getsockname()[0]); s.close()
    except OSError:
        pass
    try:
        ips.update(i[4][0] for i in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET))
    except OSError:
        pass
    rest = sorted(ip for ip in ips if not ip.startswith('127.') and ip not in first)
    return [ip for ip in first if not ip.startswith('127.')] + rest


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--port', type=int, default=80)
    ap.add_argument('--bind', default='0.0.0.0')
    a = ap.parse_args()
    if not (SITE / 'menu' / 'index.html').exists():
        raise SystemExit('No local build yet. Run:  python tools/build_menu.py --local')
    srv = http.server.ThreadingHTTPServer((a.bind, a.port), functools.partial(Handler, directory=str(SITE)))
    port = '' if a.port == 80 else f':{a.port}'
    print('The Breez menu is on the hotel Wi-Fi at:', flush=True)
    for ip in addresses() or ['<this computer\'s address>']:
        print(f'   http://{ip}{port}/menu/', flush=True)
    print('Press Ctrl+C to stop.', flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
