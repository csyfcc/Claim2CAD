#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Experiment 7: strata of the evidence gap, by co-occurrence of the four fields

Input : simulation/scan_v3.csv (110 patents scanned, 66 device patents)
        claim_readthrough_15.csv (the fifteen patents read by hand)
Output: gap_strata.csv and a terminal summary

The four fields are the ones a synthesis needs (slots F2, F3, F5 and F6):
  F2 joint structure  n_joint > 0     F3 dimension  n_dim > 0
  F5 driver           m_act  > 0      F6 timing claim  timing > 0
Strata:
  L1 all four present    -> solvable as stated
  L2 exactly one missing -> one quantity has to be recovered
  L3 two or more missing -> needs outside knowledge, or not representable
"""
import os
import csv
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, 'simulation')
FIELDS = [('F2', 'joint structure', 'n_joint'), ('F3', 'dimension', 'n_dim'),
          ('F5', 'driver', 'm_act'), ('F6', 'timing claim', 'timing')]


def load(path):
    with open(path, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def num(v, d=0.0):
    try:
        return float(v)
    except Exception:
        return d


rows = load(os.path.join(SIM, 'scan_v3.csv'))
dev = [r for r in rows if r['cls'] == 'device']

print('device patents: %d' % len(dev))
print('\n=== availability of the four fields ===')
for code, name, key in FIELDS:
    k = sum(1 for r in dev if num(r[key]) > 0)
    print('  %s %-16s %2d/66 = %.3f' % (code, name, k, k / 66))

print('\n=== distribution of the gap pattern ===')
pat = collections.Counter()
for r in dev:
    key = ''.join('1' if num(r[k]) > 0 else '0' for _, _, k in FIELDS)
    pat[key] += 1
for key, n in pat.most_common():
    miss = [name for (c, name, _), b in zip(FIELDS, key) if b == '0']
    tag = 'complete' if not miss else 'missing ' + '/'.join(miss)
    print('  %s  %2d patents   %s' % (key, n, tag))


def layer(r):
    key = ''.join('1' if num(r[k]) > 0 else '0' for _, _, k in FIELDS)
    zeros = key.count('0')
    return 'L1' if zeros == 0 else ('L2' if zeros == 1 else 'L3'), key


lc = collections.Counter(layer(r)[0] for r in dev)
print('\n=== strata ===', dict(lc))
for L in ('L1', 'L2', 'L3'):
    rep = [r['patent'] for r in dev if layer(r)[0] == L][:3]
    print('  %s: %2d patents, e.g. %s' % (L, lc[L], ' / '.join(rep)))

out = []
for r in dev:
    L, key = layer(r)
    out.append(dict(patent=r['patent'], layer=L,
                    pattern=key, n_mark=int(num(r['n_mark'])), n_joint=int(num(r['n_joint'])),
                    n_dim=int(num(r['n_dim'])), m_act=int(num(r['m_act'])),
                    timing=int(num(r['timing'])), n_func=int(num(r['n_func'])),
                    n_gap=int(num(r['n_gap']))))
with open(os.path.join(HERE, 'gap_strata.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)

hand = load(os.path.join(HERE, 'claim_readthrough_15.csv'))
print('\n=== cross-check against the fifteen patents ===')
dbl = collections.Counter(h['dual_chain_verdict'] for h in hand)
print('  dual-chain verdict:', dict(dbl))
dim0 = sum(1 for h in hand if h['dimension_value'].startswith('0'))
print('  no dimension in the claims: %d/15 (the description has to be read one by one, '
      'and nothing is filled in from it under the claim-only rule)' % dim0)
both = sum(1 for h in hand if 'place' in h['dimension_value'] and not h['dimension_value'].startswith('0'))
print('  dimension present in the claims: %d/15' % both)

print('\n  stratum of each of the fifteen in the 66-patent scan:')
for h in hand:
    pid = h['patent_id']
    r = next((x for x in dev if x['patent'] == pid), None)
    if r is None:
        print('    %-14s %-28s not in the device set' % (pid, h['short_name']))
    else:
        L, key = layer(r)
        print('    %-14s %-28s dual chain = %-3s stratum = %s %s'
              % (pid, h['short_name'], h['dual_chain_verdict'], L, key))
print('\nwrote gap_strata.csv')
