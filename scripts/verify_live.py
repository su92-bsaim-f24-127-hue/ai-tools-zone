#!/usr/bin/env python3
"""Post-deploy verification for aitoolszone.tech (round 4, 2026-11-29).

Usage:  python3 scripts/verify_live.py https://aitoolszone.tech
        python3 scripts/verify_live.py http://localhost:8077   (local build)

Checks (PASS/FAIL each):
 a. Homepage + 3 product pages return 200 and contain no ratings remnants.
 b. Every WhatsApp order link points to wa.me/923430173923.
 c. Homepage <title> matches the repo title (when run from the repo root);
    exactly one <h1> on every sitemap page.
 d. sitemap.xml + robots.txt return 200; every sitemap URL returns 200
    (redirects and 404s are reported).
 e. No datePublished / dateModified / sitemap lastmod later than today.
 f. /refund-policy/ and /terms/ exist and link to each other.
 g. Homepage has no "Direct Settlement" text and no payment card labelled PKR.
Exit code 0 only if every check passes.
"""
import json, re, sys, urllib.request, urllib.error
from datetime import date
from pathlib import Path

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'https://aitoolszone.tech').rstrip('/')
TODAY = date.today().isoformat()
results = []
def report(name, ok, detail=''):
    results.append(ok)
    print(('PASS' if ok else 'FAIL'), '-', name, ('| ' + detail if detail else ''))
def fetch(path):
    req = urllib.request.Request(BASE + path, headers={'User-Agent': 'verify_live/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode('utf-8', 'ignore'), r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, '', ''
    except Exception as e:
        return 0, '', str(e)

# --- gather sitemap ---
sm_status, sm, _ = fetch('/sitemap.xml')
urls = re.findall(r'<loc>([^<]+)</loc>', sm)
paths = [u[len(BASE):] if u.startswith(BASE) else '/' + u.split('/', 3)[-1] for u in urls]
lastmods = re.findall(r'<lastmod>([^<]+)</lastmod>', sm)

# a. status + ratings remnants
bad_words = ['aggregateRating', 'ratingValue', 'reviewCount', 'Verified customer review', '4.8']
sample = ['/', '/products/chatgpt-plus/', '/products/gemini-pro/', '/products/claude-pro/']
a_ok, a_detail = True, ''
pages = {}
for p in sample + [x for x in paths if x not in sample]:
    st, body, _ = fetch(p)
    pages[p] = (st, body)
for p in sample:
    st, body = pages[p]
    if st != 200: a_ok, a_detail = False, f'{p} returned {st}'
    for w in bad_words:
        if w in body: a_ok, a_detail = False, f'{p} contains "{w}"'
report('a. homepage + 3 product pages: 200, no ratings remnants', a_ok, a_detail)

# b. WhatsApp links
wa_bad = []
for p, (st, body) in pages.items():
    for href in re.findall(r'href="(https://wa\.me/[^"]+)"', body):
        if not href.startswith('https://wa.me/923430173923'): wa_bad.append((p, href))
report('b. all WhatsApp links point to wa.me/923430173923', not wa_bad, str(wa_bad[:3]) if wa_bad else f'{sum(len(re.findall(chr(34).join(["href=","https://wa.me/"]), b)) for _, b in pages.values())} links checked across {len(pages)} pages')

# c. title + single h1
home = pages['/'][1]
title = re.search(r'<title>([^<]+)</title>', home)
repo_title = None
idx = Path('index.html')
if idx.exists():
    m = re.search(r'<title>([^<]+)</title>', idx.read_text(errors='ignore'))
    repo_title = m.group(1) if m else None
title_ok = (repo_title is None) or (title and title.group(1) == repo_title)
h1_bad = [p for p, (st, b) in pages.items() if st == 200 and len(re.findall(r'<h1[\s>]', b)) != 1]
report('c. homepage title matches repo; one <h1> per page', bool(title_ok and not h1_bad),
       (f'title="{title.group(1) if title else None}"') + (f' h1 problems: {h1_bad[:3]}' if h1_bad else ''))

# d. sitemap/robots + every URL 200
rb_status, _, _ = fetch('/robots.txt')
not200 = [(p, pages[p][0]) for p in paths if pages.get(p, (0,))[0] != 200]
report('d. sitemap.xml + robots.txt 200; every sitemap URL 200', sm_status == 200 and rb_status == 200 and not not200,
       f'sitemap {sm_status}, robots {rb_status}, {len(paths)} URLs, failures: {not200[:5]}')

# e. no future dates
future = [d for d in lastmods if d > TODAY]
for p, (st, body) in pages.items():
    for m in re.findall(r'"date(?:Published|Modified)":\s*"(\d{4}-\d{2}-\d{2})"', body):
        if m > TODAY: future.append((p, m))
report('e. no future datePublished/dateModified/lastmod', not future, str(future[:4]) if future else f'today is {TODAY}')

# f. refund-policy <-> terms cross-links
rp = pages.get('/refund-policy/', (0, '')); tm = pages.get('/terms/', (0, ''))
f_ok = rp[0] == 200 and tm[0] == 200 and '/terms/' in rp[1] and '/refund-policy/' in tm[1]
report('f. /refund-policy/ and /terms/ exist and link to each other', f_ok,
       f'refund {rp[0]}, terms {tm[0]}, refund->terms {"/terms/" in rp[1]}, terms->refund {"/refund-policy/" in tm[1]}')

# g. homepage payment cards
g_bad = []
if 'Direct Settlement' in home: g_bad.append('contains "Direct Settlement"')
if re.search(r'class="pay-card[^"]*"[^>]*>\s*<[^>]+>\s*PKR\s*<', home): g_bad.append('payment card labelled PKR')
report('g. homepage: no "Direct Settlement", no PKR-labelled payment card', not g_bad, str(g_bad))

print()
print('OVERALL:', 'PASS' if all(results) else 'FAIL', f'({sum(results)}/{len(results)} checks passed)')
sys.exit(0 if all(results) else 1)
