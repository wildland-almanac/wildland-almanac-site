#!/usr/bin/env python
"""site_common.py -- what every page of the site shares (12-07), applied after any build and checked by check_site.py.

  - the head: a viewport tag, a description, and link-preview tags (Open Graph and Twitter card), between markers so a
    re-run replaces them;
  - one footer line on every page (FOOTLINE); a page may carry its own note above it;
  - "CC BY 4.0" everywhere, never a bare "CC BY";
  - American percent style: "15%", not "15 %".

usage: python site_common.py [<repo root>]      normalizes every page in place and prints what changed
"""
import glob
import html as H
import os
import re
import sys

SITE = 'https://wildlandalmanac.org/'
PREVIEW_IMG = SITE + 'img/agb_2025_conus.png'
VIEWPORT = '<meta name="viewport" content="width=device-width, initial-scale=1">'
FOOTLINE = ('<p class="footline">The Wildland Almanac &middot; release 2027.0 &middot; CC&nbsp;BY&nbsp;4.0 &middot; '
            '<a href="https://source.coop/wildland-almanac">Data on Source Cooperative&nbsp;&#8599;</a> &middot; '
            '<a href="data.html">Data Guide</a> &middot; <a href="shows.html">What It Shows</a> &middot; '
            '<a href="benchmarking.html">Benchmarking</a> &middot; <a href="use.html">Use It</a> &middot; '
            '<a href="about.html">About</a> &middot; '
            '<a href="https://github.com/wildland-almanac/wildland-almanac-site/issues">Report an issue&nbsp;&#8599;</a></p>')
FOOTLINE_CSS = '.footline{margin:12px 0 0;font-size:13px;line-height:1.6;color:var(--muted)}'

DESC = {
    'index.html': 'An open, frequently updated record of how forests, shrublands and grasslands change: California and the '
                  'contiguous U.S. at 30 m from Landsat, and the world at 500 m from MODIS. Free under CC BY 4.0.',
    'data.html': 'Every layer of the Wildland Almanac, release 2027.0: units, years, masks, grids, what to know before analysis, '
                 'license and citation.',
    'explore.html': 'View every layer and year of the Wildland Almanac in your browser, streamed from Source Cooperative.',
    'use.html': 'How to stream, download and analyze the Wildland Almanac in ArcGIS Pro, QGIS, Python and R.',
    'about.html': 'Who makes the Wildland Almanac, how it got started, and how to report an issue.',
    'shows.html': 'What the Wildland Almanac shows about four decades of change in California, the contiguous U.S. and the world.',
    'benchmarking.html': 'How each Wildland Almanac layer compares with field measurements, airborne lidar and other maps, '
                         'for California, the contiguous U.S. and the world.',
}
def guard():
    """The internal-term and voice lists (site_guard.py). They are kept in the project's private repo, beside this one, because
    this repo is public; WA_SITE_GUARD may name the folder instead. The tools refuse to run without them."""
    d = os.environ.get('WA_SITE_GUARD')
    if not d:
        base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        hits = glob.glob(os.path.join(base, '*', 'wa_docs', 'site_guard.py'))
        d = os.path.dirname(hits[0]) if hits else ''
    sys.path.insert(0, d)
    try:
        import site_guard
    except ImportError:
        sys.exit('site_guard.py not found: set WA_SITE_GUARD to the folder that holds it')
    return site_guard


META_RE = re.compile(r'\s*<!--site-meta-->.*?<!--/site-meta-->', re.S)


def text(s):
    s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', s, flags=re.S)
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def description(name, t):
    if name in DESC:
        return DESC[name]
    if '<p class="layers">' in t:                                  # a benchmark property page
        m = re.search(r'<title>(.*?)</title>', t, re.S)
        return (text(m.group(1)) if m else 'Benchmarks') + ': what holds up, what to watch for, and the tests behind it.'
    m = re.search(r'<p class="(?:lede|sub|intro)[^"]*">(.*?)</p>', t, re.S) or re.search(r'<main.*?<p[^>]*>(.*?)</p>', t, re.S)
    d = text(m.group(1)) if m else ''
    if len(d) > 200:
        d = d[:200].rsplit(' ', 1)[0].rstrip(',;:') + '…'
    return d or DESC['index.html']


def head_tags(name, t):
    m = re.search(r'<title>(.*?)</title>', t, re.S)
    title = text(m.group(1)) if m else 'The Wildland Almanac'
    d = description(name, t)
    a = lambda s: H.escape(s, quote=True)
    url = SITE + ('' if name == 'index.html' else name)
    return ('\n<!--site-meta-->\n'
            f'<meta name="description" content="{a(d)}">\n'
            f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="The Wildland Almanac">\n'
            f'<meta property="og:title" content="{a(title)}">\n<meta property="og:description" content="{a(d)}">\n'
            f'<meta property="og:url" content="{a(url)}">\n<meta property="og:image" content="{PREVIEW_IMG}">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n<!--/site-meta-->')


def pct_us(t):
    """'15 %' -> '15%' outside style blocks, including the ' %' units the page scripts append."""
    out = []
    for part in re.split(r'(<style.*?</style>)', t, flags=re.S):
        if not part.startswith('<style'):
            part = re.sub(r'(\d)(?: |&nbsp;|&#8239;|&#160;| | )%', r'\1%', part)
            part = re.sub(r"(['\"`])(?: |&nbsp;| | )%", r'\1%', part)      # + ' %' and + ' % of ...' in scripts
        out.append(part)
    return ''.join(out)


def cc_by(t):
    return re.sub(r'CC(&nbsp;| )BY(?!(?:&nbsp;| )4\.0)', r'CC\1BY\g<1>4.0', t)


def normalize(name, t):
    t = META_RE.sub('', t)
    if 'name="viewport"' not in t:
        t = re.sub(r'(<meta charset="[^"]*">)', r'\1\n' + VIEWPORT, t, count=1)
    t = re.sub(r'(<title>.*?</title>)', lambda m: m.group(1) + head_tags(name, t), t, count=1, flags=re.S)
    return cc_by(pct_us(t))


def pages(root):
    return sorted(f for f in os.listdir(root) if f.endswith('.html'))


def main(root):
    n = 0
    for f in pages(root):
        p = os.path.join(root, f)
        t = open(p, encoding='utf-8', newline='').read()            # keep each file's line endings
        u = normalize(f, t)
        if u != t:
            open(p, 'w', encoding='utf-8', newline='').write(u)
            n += 1
    print(f'site_common: {n} of {len(pages(root))} pages normalized')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
