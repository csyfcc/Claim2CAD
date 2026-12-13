#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run-to-run agreement over the 66 patents (Experiment 3): edge-level set agreement and field fill rate"""
import json, os, re, sys, difflib, csv

BASE = '/tmp/cfgslot'
A = os.path.join(BASE, 'out66a', 'FULL')
B = os.path.join(BASE, 'out66b', 'FULL')
IDS = [l.strip() for l in open(os.path.join(BASE, 'ids66.txt'), encoding='utf-8') if l.strip()]


def norm(s):
    s = str(s or "")
    s = re.sub(r"[（(].*?[)）]", "", s)
    # function words and generic part words of the Chinese text, dropped before two
    # runs are compared, otherwise the same joint is written slightly differently
    for w in ["所述", "的", "组件", "装置", "机构", "部件", "构件"]:
        s = s.replace(w, "")
    return s.strip()


def same(x, y):
    x, y = norm(x), norm(y)
    if not x or not y:
        return False
    if x == y or x in y or y in x:
        return True
    return difflib.SequenceMatcher(None, x, y).ratio() >= 0.72


def load(p):
    if not os.path.exists(p):
        return None
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception:
        return None
    return d.get('obj') or None


def edges(obj):
    out = []
    if not obj:
        return out
    for j in obj.get('joints', []) or []:
        s, t = j.get('src'), j.get('dst')
        if s and t:
            out.append((str(s), str(t), j))
    return out


def align(ea, eb):
    used = [False] * len(eb)
    m = 0
    for s, t, _ in ea:
        for i, (s2, t2, _) in enumerate(eb):
            if used[i]:
                continue
            if (same(s, s2) and same(t, t2)) or (same(s, t2) and same(t, s2)):
                used[i] = True
                m += 1
                break
    return m


def kappa(a, b, c, d):
    n = a + b + c + d
    if n == 0:
        return None
    po = (a + d) / n
    pe = ((a + b) * (a + c) + (c + d) * (b + d)) / (n * n)
    if abs(1 - pe) < 1e-12:
        return None
    return (po - pe) / (1 - pe)


rows = []
TA = TB = TM = 0
ka, kb, kc = 0, 0, 0
fillA, fillB = {}, {}
probe = None

for pid in IDS:
    oa, ob = load(os.path.join(A, pid + '.json')), load(os.path.join(B, pid + '.json'))
    ea, eb = edges(oa), edges(ob)
    m = align(ea, eb)
    a, b, c = m, len(ea) - m, len(eb) - m
    TA += len(ea); TB += len(eb); TM += m
    ka += a; kb += b; kc += c
    nj = len(oa.get('joints', []) or []) if oa else 0
    nj2 = len(ob.get('joints', []) or []) if ob else 0
    rows.append(dict(patent=pid, joints_a=nj, joints_b=nj2, edges_a=len(ea),
                     edges_b=len(eb), both=a, only_a=b, only_b=c,
                     f1='' if (len(ea) + len(eb)) == 0 else round(2 * a / (len(ea) + len(eb)), 3)))
    if probe is None and oa:
        probe = oa
    # fill rate of each field
    for tag, obj, acc in (('A', oa, fillA), ('B', ob, fillB)):
        if not obj:
            continue
        for j in obj.get('joints', []) or []:
            for k, v in j.items():
                tot = acc.setdefault(k, [0, 0])
                tot[0] += 1
                if v not in (None, '', [], {}):
                    tot[1] += 1

P = ka / max(TA, 1)
R = ka / max(TB, 1)
F = 2 * ka / max(TA + TB, 1)
print(f'patents {len(rows)}  edges A={TA} B={TB} matched={TM}')
print(f'micro average  P={P:.3f}  R={R:.3f}  F1={F:.3f}')
fs = [r['f1'] for r in rows if r['f1'] != '']
print(f'per patent F1: mean {sum(fs)/len(fs):.3f}  min {min(fs):.3f}  max {max(fs):.3f}  n {len(fs)}')
print('\nedge count and F1, first ten:')
for r in rows[:10]:
    print(f"  {r['patent']:14s} A={r['edges_a']:3d} B={r['edges_b']:3d} "
          f"both={r['both']:3d} F1={r['f1']}")
print('\nnote: an edge set has no universe of true negatives, so Cohen kappa does not apply here'
      ' and set agreement F1 is reported instead')
print('\ntop-level keys of obj:', list(probe) if probe else 'n/a')
print('\nfill rate of each field, run A and run B:')
for k in sorted(fillA):
    a0, a1 = fillA[k]
    b0, b1 = fillB.get(k, (0, 0))
    print(f'  {k:12s} {a1}/{a0} = {a1/max(a0,1):.3f}   |   {b1}/{b0} = {b1/max(b0,1):.3f}')

with open(os.path.join(BASE, 'kappa66.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print('\nwrote kappa66.csv')