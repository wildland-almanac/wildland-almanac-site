#!/usr/bin/env python
"""check_site.py -- check the site before a push (12-04).

  - every local href / src in every page resolves to a file in the repo, and every #anchor to an id in its target page;
  - no placeholder links (href="#") are left;
  - no internal path, run id or name is left anywhere (the list import_shows.py uses);
  - reports which pages still mention v2026.1, for a read-through (an earlier release is mentioned on purpose in places).

usage: python check_site.py [<repo root>]
"""
import os
import re
import sys
from urllib.parse import unquote

DENY = re.compile(r'Z:\\|Z:/|/dfs\d|_cc_work|forestsignal|sandbox|261116|261021|M8g2|\bMike\b|FOGGY|mgoulden(?!@uci\.edu)|wa_findings'
                  r'|wa_global|\bharness\b', re.I)       # the public contact address on about.html is meant to be there
DENY_TEXT = re.compile(r'MOCK-UP|[Mm]ock-up')             # in the visible text only (script comments are not shown)
# Public voice (12-07): no em-dashes, American spelling, no build vocabulary, no review-host meta tag. Checked in the visible text
# and in the chart text (titles, subtitles, labels) the pages carry in their data.
VOICE = re.compile(r'—|&mdash;|\b(colour\w*|modell\w+|favour\w*|finalis\w*|summaris\w*|labell\w+|'
                   r'centre\w*|neighbour\w*|behaviour\w*|catalogue|organis\w+|recognis\w+|normalis\w+|grey|levell\w+|centimetre\w*|kilometre\w*|programmes?)\b|'
                   r'\b(re-run|rerun|posted build|earlier build|this build|scorecard|card\'s)\b', re.I)
META = re.compile(r'<meta\s+name="claude:', re.I)
TAG = re.compile(r'<(?:a|img|link|script|source)\b[^>]*>', re.I)
REF = re.compile(r'''(?:href|src)\s*=\s*["']([^"']+)["']''', re.I)
IDS = re.compile(r'''\sid\s*=\s*["']([^"']+)["']''', re.I)


def main(root):
    pages = sorted(f for f in os.listdir(root) if f.endswith('.html'))
    text = {p: open(os.path.join(root, p), encoding='utf-8-sig').read() for p in pages}
    ids = {p: set(IDS.findall(t)) for p, t in text.items()}
    bad, n = [], 0
    for p, t in text.items():
        body = re.sub(r'<script\b.*?</script>', '', t, flags=re.S | re.I)      # links built in scripts are not checked here
        for m in DENY_TEXT.finditer(body):
            bad.append((p, body[max(0, m.start() - 60):m.end() + 30].replace('\n', ' '), 'internal string'))
        for tag in TAG.findall(body):
            r = REF.search(tag)
            if not r:
                continue
            ref = r.group(1)
            n += 1
            if ref == '#':
                # a nav link to the page itself (class="here"/"on") or a link the page's script fills in (it has an id) is meant
                if not re.search(r'class="[^"]*\b(here|on)\b|\sid=', tag):
                    bad.append((p, tag, 'placeholder link'))
                continue
            if re.match(r'^(https?:|mailto:|data:|//)', ref):
                continue
            path, _, anchor = ref.partition('#')
            path = unquote(path.split('?')[0])
            target = p if path == '' else os.path.normpath(path)
            if path and not os.path.exists(os.path.join(root, target)):
                bad.append((p, ref, 'missing file'))
            elif anchor and target.endswith('.html') and anchor not in ids.get(target, set()):
                bad.append((p, ref, 'missing anchor'))
        for m in DENY.finditer(t):
            bad.append((p, t[max(0, m.start() - 60):m.end() + 30].replace('\n', ' '), 'internal string'))
        if META.search(t):
            bad.append((p, META.search(t).group(0), 'review-host meta'))
        vis = re.sub(r'<style\b.*?</style>', ' ', body, flags=re.S | re.I)
        vis = re.sub(r'<[^>]+>', ' ', vis)
        chart = ' '.join(re.findall(r'"(?:title|sub|name|label|note|cap|xLabel|yLabel)":"([^"]*)"', t))
        for src in (vis, chart):
            for m in VOICE.finditer(src):
                bad.append((p, src[max(0, m.start() - 50):m.end() + 30].replace('\n', ' '), 'voice'))
    for p, r, why in bad:
        print(f'  {why:16s} {p}: {r}')
    print(f'{len(pages)} pages, {n} links checked, {len(bad)} problems')
    old = {p: len(re.findall(r'v?2026\.1', t)) for p, t in text.items()}
    print('pages mentioning 2026.1: ' + ', '.join(f'{p} {k}' for p, k in old.items() if k))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
