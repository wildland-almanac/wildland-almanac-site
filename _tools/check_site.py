#!/usr/bin/env python
"""check_site.py -- check the site before a push (12-04).

  - every local href / src in every page resolves to a file in the repo, and every #anchor to an id in its target page;
  - no placeholder links (href="#") are left;
  - no internal path, run id or name is left anywhere (the lists live in the project's private repo: site_guard.py);
  - every page shares the head tags, the footer line, "CC BY 4.0" and the "15%" style of site_common.py;
  - reports which pages still mention v2026.1, for a read-through (an earlier release is mentioned on purpose in places).

usage: python check_site.py [<repo root>]
"""
import os
import re
import sys
from urllib.parse import unquote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import site_common as SC  # noqa: E402
G = SC.guard()   # the internal-term and voice lists, kept in the project's private repo
DENY, DENY_TEXT, VOICE, META = G.DENY, G.DENY_TEXT, G.VOICE, G.META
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
        # what every page shares (site_common.py, 12-07): run site_common.py after any build
        if SC.normalize(p, t) != t:
            bad.append((p, 'not normalized: run _tools/site_common.py', 'shared'))
        if SC.FOOTLINE not in t:
            bad.append((p, 'the shared footer line (site_common.FOOTLINE) is missing', 'shared'))
    meth = []                                  # method words (site_guard.METHOD): reported, not failed; each should be deliberate
    for p, t in text.items():
        v = re.sub(r'<[^>]+>', ' ', re.sub(r'<script\b.*?</script>|<style\b.*?</style>', ' ', t, flags=re.S | re.I))
        meth += [(p, m.group(0)) for m in getattr(G, 'METHOD', re.compile('(?!)')).finditer(v)]
    for p, r, why in bad:
        print(f'  {why:16s} {p}: {r}')
    print(f'{len(pages)} pages, {n} links checked, {len(bad)} problems')
    if meth:
        from collections import Counter
        print('method words (each should be deliberate): ' + ', '.join(f'{p} {w!r}' for (p, w), k in Counter(meth).items()))
    old = {p: len(re.findall(r'v?2026\.1', t)) for p, t in text.items()}
    print('pages mentioning 2026.1: ' + ', '.join(f'{p} {k}' for p, k in old.items() if k))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
