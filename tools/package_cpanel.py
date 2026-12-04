#!/usr/bin/env python3
"""Package build/cpanel/ into upload parts for cPanel File Manager, and prove they are complete.

    BREEZ_TARGET=cpanel python tools/build_site.py
    python tools/package_cpanel.py

Writes build/breez-partN.zip (each under the 10 MB browser-upload limit), build/MANIFEST.sha256 (every file of the
site with its SHA-256) and build/PARTS.sha256 (the zips themselves). The manifest also goes inside the last part,
so the server copy can be checked after extraction (tools/verify_deploy.php).

The top-level .htaccess is left out on purpose: the server already has a cPanel-managed block in it, which the
deploy merges with build/cpanel/.htaccess (docs/DEPLOYMENT_GUIDE.md). Parts never share a file, so extraction
order does not matter; extract 1, 2, 3... for a predictable log.
"""
import hashlib, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'build/cpanel'
OUT = ROOT / 'build'
LIMIT = 7_500_000      # bytes of content per part; compressed parts stay well under 10 MB

def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    if not (SRC / 'index.html').exists(): sys.exit('build/cpanel is missing: run BREEZ_TARGET=cpanel python tools/build_site.py first')
    for old in OUT.glob('breez-part*.zip'): old.unlink()
    files = sorted(p for p in SRC.rglob('*') if p.is_file() and p.relative_to(SRC).as_posix() != '.htaccess')
    manifest = {p.relative_to(SRC).as_posix(): sha(p.read_bytes()) for p in files}
    mtext = ''.join(f'{h}  {n}\n' for n, h in manifest.items())
    (OUT / 'MANIFEST.sha256').write_text(mtext, newline='\n')

    parts, cur, size = [], [], 0
    for p in files:
        s = p.stat().st_size
        if cur and size + s > LIMIT: parts.append(cur); cur, size = [], 0
        cur.append(p); size += s
    parts.append(cur)

    zips = []
    for i, ps in enumerate(parts, 1):
        z = OUT / f'breez-part{i}.zip'
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
            for p in ps: zf.write(p, p.relative_to(SRC).as_posix())
            if i == len(parts): zf.writestr('MANIFEST.sha256', mtext)
        zips.append(z)

    # verification: every zip is readable, no file is in two parts, together they hold exactly the manifest,
    # and every member's bytes hash to the manifest value
    seen = {}
    for z in zips:
        with zipfile.ZipFile(z) as zf:
            bad = zf.testzip()
            if bad: sys.exit(f'CORRUPT: {z.name} member {bad}')
            for n in zf.namelist():
                if n == 'MANIFEST.sha256': continue
                if n in seen: sys.exit(f'DUPLICATE: {n} in {seen[n]} and {z.name}')
                if sha(zf.read(n)) != manifest.get(n): sys.exit(f'HASH MISMATCH: {n} in {z.name}')
                seen[n] = z.name
    missing = set(manifest) - set(seen)
    if missing: sys.exit(f'MISSING from parts: {sorted(missing)[:10]}')
    if max(z.stat().st_size for z in zips) >= 10_000_000: sys.exit('A part is over the 10 MB upload limit')

    ptext = ''.join(f'{sha(z.read_bytes())}  {z.name}\n' for z in zips)
    (OUT / 'PARTS.sha256').write_text(ptext, newline='\n')
    for z in zips:
        with zipfile.ZipFile(z) as zf: n = len(zf.namelist())
        print(f'{z.name}: {n} entries, {z.stat().st_size / 1e6:.2f} MB')
    print(f'verified: {len(manifest)} files, each in exactly one part, hashes match; manifest in {zips[-1].name}')
    print(ptext, end='')

if __name__ == '__main__':
    main()
