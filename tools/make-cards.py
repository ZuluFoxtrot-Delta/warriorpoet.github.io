#!/usr/bin/env python3
"""Build og share cards for poems using the STAND-TO card template.

Usage:
  python3 tools/make-cards.py          # every poem still pointing at og/default.png
  python3 tools/make-cards.py slug ... # specific poems

Writes og/<slug>.png (1200x630) and repoints that poem's og:image at the new
file. Title comes from the page <title>, collection from search.json in the
same folder. Requires Pillow. Downloads EB Garamond to temp on first run.
"""
import json, os, re, sys, tempfile, urllib.request
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OG, POEMS = os.path.join(ROOT, 'og'), os.path.join(ROOT, 'poems')
BASE = os.path.join(ROOT, 'tools', 'card-base.png')
SITE = 'https://writingsofawarriorpoetzfox.com'
FONT_URL = 'https://github.com/google/fonts/raw/main/ofl/ebgaramond/EBGaramond%5Bwght%5D.ttf'
TITLE_COL, LABEL_COL, EMBER = (233, 226, 212), (150, 142, 130), (168, 69, 42)
X, MAXW, TITLE_BASE, LABEL_BASE = 89, 1030, 234, 116
LABEL_W, LABEL_CAP = 133, 17

_scratch = ImageDraw.Draw(Image.new('L', (4, 4)))


def font(size, wght):
    cache = os.path.join(tempfile.gettempdir(), 'EBGaramond-var.ttf')
    if not os.path.exists(cache):
        urllib.request.urlretrieve(FONT_URL, cache)
    f = ImageFont.truetype(cache, size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def cap_height(size):
    img = Image.new('L', (size * 3, size * 3), 0)
    ImageDraw.Draw(img).text((10, size * 2), 'H', font=font(size, 500), fill=255, anchor='ls')
    box = img.getbbox()
    return 0 if not box else box[3] - box[1]


def line_width(text, f, track):
    return sum(_scratch.textlength(c, font=f) for c in text) + track * max(len(text) - 1, 0)


def render(title, label, out):
    img = Image.open(BASE).convert('RGB')
    d = ImageDraw.Draw(img)

    lsize = next(s for s in range(14, 40) if cap_height(s) >= LABEL_CAP)
    lf = font(lsize, 500)
    track = 1.0
    for _ in range(40):
        w = line_width(label, lf, track)
        if abs(w - LABEL_W) <= 2:
            break
        track += (LABEL_W - w) / max(len(label) - 1, 1)
    track = max(track, 0.2)
    x = X
    for ch in label:
        d.text((x, LABEL_BASE), ch, font=lf, fill=LABEL_COL, anchor='ls')
        x += d.textlength(ch, font=lf) + track

    size = 90
    while size > 58:
        tf = font(size, 500)
        if d.textlength(title, font=tf) <= MAXW:
            break
        size -= 2
    tf = font(size, 500)
    d.text((X, TITLE_BASE), title, font=tf, fill=TITLE_COL, anchor='ls')
    d.rectangle([90, 267, 170, 271], fill=EMBER)
    img.save(out, optimize=True)
    return size


def needs_card(path):
    return 'og/default.png' in open(path, encoding='utf-8').read()


def main(argv):
    data = {}
    sj = os.path.join(ROOT, 'search.json')
    if os.path.exists(sj):
        data = {e['u'].split('/')[-1][:-5]: e for e in json.load(open(sj, encoding='utf-8'))}
    if argv:
        targets = argv
    else:
        targets = sorted(f[:-5] for f in os.listdir(POEMS)
                         if f.endswith('.html') and needs_card(os.path.join(POEMS, f)))
    if not targets:
        print('nothing to do: every poem already has its own card')
        return 0
    for slug in targets:
        page = os.path.join(POEMS, slug + '.html')
        html = open(page, encoding='utf-8').read()
        m = re.search(r'<title>(.*?) \| Writings of a Warrior Poet</title>', html)
        title = m.group(1) if m else slug.replace('-', ' ').title()
        label = data.get(slug, {}).get('c', '').upper()
        size = render(title, label, os.path.join(OG, slug + '.png'))
        if 'og/default.png' in html:
            html = html.replace(SITE + '/og/default.png', f'{SITE}/og/{slug}.png')
            open(page, 'w', encoding='utf-8').write(html)
        print(f'{slug}: card written (title {size}px), og:image repointed')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
