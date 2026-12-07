#!/usr/bin/env python
"""import_shows.py -- bring the "What It Shows" pages into the site.

The findings pages are built outside this repo, by the findings engines:
  CONUS and California 30 m   forestsignal\\wa_findings\\wf_build30.py  -> wa_30m_findings_conus.html, wa_30m_findings_ca.html, maps30\\, maps30ca\\
  Global 500 m                forestsignal\\wa_global\\sandbox\\findings_20261129\\fd_build_pages.py -> wa_global_findings.html, maps\\
Those builds are review mock-ups. This script turns each into a site page:
  - drops the mock-up banner; wires the header, crumbs, footer and in-page links to the site's pages;
  - copies only the map images a page uses into img/shows/<product>/ and points the page at them;
  - removes internal issue numbers ("(I24)") from the text;
  - scrubs the embedded data (const D = {...}): drops blocks the page does not use and any string that carries an internal
    path, run id or name; then refuses to write the page if any such string is left anywhere in it.
Re-run it after every rebuild of a findings page.

usage: python import_shows.py --conus <dir with wa_30m_findings_conus.html + maps30> --ca <same dir, wa_30m_findings_ca.html + maps30ca>
                              --global <dir with wa_global_findings.html + maps> [--site <repo root>]
"""
import argparse
import json
import os
import re
import shutil
import sys

PAGES = {  # product: (source html, source map folder, site page, image folder, crumb, footer name, source.coop dataset)
    'conus': ('wa_30m_findings_conus.html', 'maps30', 'shows-conus.html', 'img/shows/conus', 'Contiguous U.S.',
              'CONUS 30 m', 'conus'),
    'ca': ('wa_30m_findings_ca.html', 'maps30ca', 'shows-california.html', 'img/shows/california', 'California',
           'California 30 m', 'california'),
    'global': ('wa_global_findings.html', 'maps', 'shows-global.html', 'img/shows/global', 'Global',
               'Global 500 m', 'global'),
}
# keys the pages never read, which hold internal comparisons and paths (dropped wherever they occur)
DROP_KEYS = {'xref', 'gauges', 'dagb_tgc', 'readout', 'rd'}
# nothing matching these may reach the public site
DENY = re.compile(r'Z:\\|Z:/|/dfs\d|_cc_work|forestsignal|sandbox|261116|261021|M8g2|\bMike\b|FOGGY|mgoulden|wa_findings|wa_global',
                  re.I)
NAV = ('<a href="data.html">Data Guide</a><a href="explore.html">View the Maps</a><a href="shows.html" class="on">What It Shows</a>'
       '<a href="benchmarking.html">Benchmarking</a><a href="use.html">Use It</a><a href="about.html">About</a>'
       '<a href="https://source.coop/wildland-almanac">Source&nbsp;&#8599;</a>')


def scrub(o, path=''):
    """Recursively drop unused blocks and internal strings from the embedded data."""
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if k in DROP_KEYS:
                continue
            if isinstance(v, str) and DENY.search(v):
                continue                                   # e.g. a 'source' path or an internal 'note'
            out[k] = scrub(v, path + '.' + k)
        return out
    if isinstance(o, list):
        return [scrub(v, path) for v in o if not (isinstance(v, str) and DENY.search(v))]
    return o


def convert(prod, src_dir, site):
    src_html, src_maps, out_html, img_dir, crumb, foot_name, ds = PAGES[prod]
    t = open(os.path.join(src_dir, src_html), encoding='utf-8').read()
    # 1. the embedded data
    i = t.index('const D = ') + len('const D = ')
    D, end = json.JSONDecoder().raw_decode(t, i)
    D = scrub(D)
    t = t[:i] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + t[end:]
    # 2. banner, header, crumbs, footer (the page inlines the stylesheet as it was when built: carry the site's later header rule)
    if '</head>' in t:
        t = t.replace('</head>', '<style>header.top .wrap{justify-content:space-between}</style>\n</head>', 1)
    else:
        t = t.replace('</style>', '</style>\n<style>header.top .wrap{justify-content:space-between}</style>', 1)
    t = re.sub(r'<div class="mockbar">.*?</div></div>\s*', '', t, count=1, flags=re.S)
    t = re.sub(r'<meta name="claude:[^"]*"[^>]*>\s*', '', t)        # the review host's display hint: not for the public site
    # American spelling (12-07): the global page is written by another engine; the CONUS and CA templates are already American
    for a, b in (('colour', 'color'), ('Colour', 'Color'), ('modelled', 'modeled'), ('favours', 'favors'), ('finalised', 'finalized'),
                 ('summarised', 'summarized'), ('labelled', 'labeled'), ('centre', 'center'), ('neighbourhood', 'neighborhood'), ('neighbours', 'neighbors'), ('neighbour', 'neighbor'),
                 ('behaviour', 'behavior'), ('normalised', 'normalized'), ('grey', 'gray'), ('programmes', 'programs'),
                 ('programme', 'program'), ('levelled', 'leveled'), ('centimetres', 'centimeters'), ('kilometres', 'kilometers')):
        t = re.sub(r'\b' + a + r'\b', b, t)
    t = re.sub(r'<a class="brand" href="#">', '<a class="brand" href="index.html">', t, count=1)
    t = re.sub(r'(<nav class="site" aria-label="Site">).*?(</nav>)', lambda m: m.group(1) + '\n    ' + NAV + '\n  ' + m.group(2),
               t, count=1, flags=re.S)
    t = re.sub(r'<div class="crumbs">.*?</div>',
               f'<div class="crumbs"><a href="index.html">Home</a> / <a href="shows.html">What It Shows</a> / {crumb}</div>',
               t, count=1, flags=re.S)
    t = re.sub(r'<footer class="site">.*?</footer>',
               f'<footer class="site"><div class="wrap">The Wildland Almanac &ndash; {foot_name}, release 2027.0, CC BY 4.0 &middot; '
               f'<a href="https://source.coop/wildland-almanac/{ds}">Data on Source Cooperative&nbsp;&#8599;</a> &middot; '
               '<a href="data.html">Data Guide</a> &middot; <a href="benchmarking.html">Benchmarking</a> &middot; '
               '<a href="shows.html">What It Shows</a></div></footer>', t, count=1, flags=re.S)
    t = t.replace('<a href="#">Benchmarking</a>', '<a href="benchmarking.html">Benchmarking</a>')
    t = t.replace('<a href="#">Documentation</a>', '<a href="data.html">Data Guide</a>')
    # the 2027.0 benchmark pages, one per product (12-04)
    bp = {'ca': 'bench-california.html', 'conus': 'bench-conus.html', 'global': 'bench-global.html'}[prod]
    t = t.replace('are on the Benchmarking pages', f'are on the <a href="{bp}">Benchmarking</a> pages')
    t = t.replace('are on the <a href="benchmarking.html">Benchmarking</a> pages', f'are on the <a href="{bp}">Benchmarking</a> pages')
    # 3. internal issue numbers: "Known issue being repaired (I1):" -> "Known issue being repaired:"
    t = re.sub(r'\s*\(I\d{1,2}\)', '', t)
    # 4. maps: copy what the page uses, repoint it
    os.makedirs(os.path.join(site, img_dir), exist_ok=True)
    used = sorted(set(re.findall(r'(?<=["\'(])' + re.escape(src_maps) + r'/([A-Za-z0-9_.\-]+\.png)', t)))
    for f in used:
        shutil.copy2(os.path.join(src_dir, src_maps, f), os.path.join(site, img_dir, f))
    t = re.sub(r'(?<=["\'(])' + re.escape(src_maps) + r'/', img_dir + '/', t)
    # 5. nothing internal may remain
    bad = sorted(set(m.group(0) for m in DENY.finditer(t)))
    if bad:
        for m in DENY.finditer(t):
            print(f'  {prod}: ...{t[max(0, m.start() - 80):m.end() + 40]!r}')
        sys.exit(f'{prod}: internal strings left in the page: {bad}; not written')
    if re.search(r'href="#"', t):
        print(f'  {prod}: note: a href="#" is left in the page')
    open(os.path.join(site, out_html), 'w', encoding='utf-8', newline='\n').write(t)
    print(f'{prod}: {out_html} ({len(t):,} chars), {len(used)} images -> {img_dir}')


def build_hub(site):
    """shows.html, the section's front page, from _tools/pages/shows.tpl.html with the shared stylesheet inlined."""
    here = os.path.dirname(os.path.abspath(__file__))
    t = open(os.path.join(here, 'pages', 'shows.tpl.html'), encoding='utf-8').read()
    css = open(os.path.join(here, 'assets', 'site.css'), encoding='utf-8').read()
    t = t.replace('/*CSS*/', css, 1).replace('/*NAV*/', NAV, 1)
    for f in re.findall(r'src="(img/shows/[^"]+)"', t):
        if not os.path.exists(os.path.join(site, f)):
            sys.exit(f'shows.html: missing image {f}; import the findings pages first')
    open(os.path.join(site, 'shows.html'), 'w', encoding='utf-8', newline='\n').write(t)
    print(f'hub: shows.html ({len(t):,} chars)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--conus'); ap.add_argument('--ca'); ap.add_argument('--global', dest='glob')
    ap.add_argument('--site', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    a = ap.parse_args()
    for prod, d in (('conus', a.conus), ('ca', a.ca), ('global', a.glob)):
        if d:
            convert(prod, d, a.site)
    build_hub(a.site)


if __name__ == '__main__':
    main()
