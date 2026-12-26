#!/usr/bin/env python3
"""Window-level comparison of KLayout DRC reports with a Calibre ASCII result database.

usage: compare.py <set directory> <report.lyrdb> [more.lyrdb ...]

Each layout is a grid of independent windows. For every rule, a window is "flagged" if a marker centre
falls in it. missed = flagged by Calibre only, extra = flagged by KLayout only. Density rules and three
KLayout-only rules are excluded.
"""
import gzip, json, re, sys, collections
import xml.etree.ElementTree as ET

SKIP = {'CHIPEDGE_R_1', 'FRAME_R_1', 'SR_CORNER_1'}
dens = re.compile(r'_D_?\d|_D$|_D_')
num = re.compile(r'(-?[\d.]+),(-?[\d.]+)')

d = sys.argv[1]
W = json.load(gzip.open(d + '/windows.json.gz'))
pitch, ncol, n, off = W['pitch'], W['ncol'], len(W['windows']), W['gap'] / 2

def window(pts, scale):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    c = int(((min(xs) + max(xs)) / 2 * scale + off) // pitch)
    r = int(((min(ys) + max(ys)) / 2 * scale + off) // pitch)
    i = r * ncol + c
    return i if 0 <= c < ncol and 0 <= i < n else -1

def calibre(path):
    res = collections.defaultdict(set)
    L = gzip.open(path, 'rt', encoding='latin-1').read().split('\n')
    prec = int(L[0].split()[1])
    i = 1
    while i + 1 < len(L):
        name = L[i].strip()
        i += 1
        if not name:
            continue
        head = L[i].split()
        i += 1 + int(head[2])
        for _ in range(int(head[0])):
            while not re.match(r'[pe] \d+ \d+', L[i]):
                i += 1
            kind, _, cnt = L[i].split()[:3]
            i += 1
            while L[i].startswith('CN'):
                i += 1
            pts = []
            for _ in range(int(cnt)):
                v = [int(t) for t in L[i].split()]
                pts += [(v[0], v[1])] if kind == 'p' else [(v[0], v[1]), (v[2], v[3])]
                i += 1
            res[name].add(window(pts, 1.0 / prec))
    return res

def klayout(paths):
    res = collections.defaultdict(set)
    for p in paths:
        for item in ET.parse(p).getroot().iter('item'):
            pts = [(float(a), float(b)) for v in item.iter('value') for a, b in num.findall(v.text or '')]
            if pts:
                res[item.findtext('category').strip("'")].add(window(pts, 1.0))
    return res

C, K = calibre(d + '/calibre.db.gz'), klayout(sys.argv[2:])
rules = [r for r in set(C) | set(K) if not dens.search(r) and r not in SKIP]
for label, a, b in (('missed', C, K), ('extra', K, C)):
    x = {r: len(a.get(r, set()) - b.get(r, set())) for r in rules}
    x = dict(sorted(((r, v) for r, v in x.items() if v), key=lambda t: -t[1]))
    print(label, sum(x.values()), x)
print('Calibre windows', sum(len(C[r]) for r in rules if r in C))
