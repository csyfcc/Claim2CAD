# -*- coding: utf-8 -*-
"""Paired comparisons of the acquisition experiment reported in Section 6.5.

Everything needed to re-run the coverage comparison is under comparison/, namely
the question ids of the shared subset, the fact families that define coverage,
and the ranked chunks that each method returned. The script prints the coverage
of the arms, the paired bootstrap difference and its 95 percent interval against
the three reranked baselines with a Holm correction over that family, and the
two secondary comparisons against the retrieval-only arms.

Only the first five chunks of a ranking enter the coverage, as in the paper. The
strict-support verdicts of the two retrieval-only arms are read from the verdict
files, while the verdicts of the judged arms are recorded as paired counts in
comparison/strict_support.log, since the judge is a model call and its per
question answers are not stored.
"""
import collections
import json
import math
import os
import random
import re
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CMP = os.path.join(HERE, "comparison")
TOP = 5
DRAWS = 10000
SEED = 42


def family_recall(qid, chunk_ids, families):
    row = families.get(qid)
    if not row:
        return None
    fams = row.get("required_fact_families") or []
    if not fams:
        return None
    got = set(chunk_ids[:TOP])
    hit = 0
    for fam in fams:
        alts = {a.get("source_id") for a in (fam.get("alternative_sources") or []) if a.get("source_id")}
        if got & alts:
            hit += 1
    return hit / len(fams)


def load_jsonl(path):
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                yield json.loads(line)


def collect(families):
    cov = collections.defaultdict(dict)
    for rec in load_jsonl(os.path.join(CMP, "egar_policy_results.jsonl")):
        name = {"InitialOnly": "Initial", "EGAR-Rule": "EGAR"}.get(rec.get("method"))
        if name:
            cov[rec["qa_id"]][name] = family_recall(rec["qa_id"], rec.get("ranked_chunk_ids") or [], families)
    for rec in load_jsonl(os.path.join(CMP, "three_rr.jsonl")):
        name = rec.get("method", "") + "+rr"
        cov[rec["qa_id"]][name] = family_recall(rec["qa_id"], rec.get("ranked_chunk_ids") or [], families)
    for rec in load_jsonl(os.path.join(CMP, "baseline_policy_results.jsonl")):
        name = rec.get("method")
        if name in ("IRCoT", "S2G-RAG", "SetR"):
            cov[rec["qa_id"]][name] = family_recall(rec["qa_id"], rec.get("ranked_chunk_ids") or [], families)
    return cov


def paired(cov, ids, other, ref="EGAR"):
    a, b = [], []
    for q in ids:
        x, y = cov[q].get(ref), cov[q].get(other)
        if x is not None and y is not None:
            a.append(x)
            b.append(y)
    return a, b


def bootstrap(a, b, draws=DRAWS, seed=SEED):
    """Mean difference, its percentile interval, and a two-sided p value.

    The p value is the share of resamples whose deviation from the observed
    difference is at least as large as the observed difference itself, which is
    the usual two-sided bootstrap verdict and equals one when the observed
    difference is zero.
    """
    rnd = random.Random(seed)
    d = [x - y for x, y in zip(a, b)]
    obs = statistics.mean(d)
    n = len(d)
    resamples = [statistics.mean([d[rnd.randrange(n)] for _ in range(n)]) for _ in range(draws)]
    lo, hi = np.percentile(resamples, [2.5, 97.5])
    far = sum(1 for s in resamples if abs(s - obs) >= abs(obs) - 1e-12)
    return obs, far / draws, lo, hi


def holm(pvals):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    adj, prev = [None] * len(pvals), 0.0
    for k, i in enumerate(order):
        prev = max(prev, min(1.0, (len(pvals) - k) * pvals[i]))
        adj[i] = prev
    return adj


def mcnemar(only_a, only_b):
    """Exact two-sided McNemar given the two discordant counts."""
    n = only_a + only_b
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(0, min(only_a, only_b) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def strict_counts(path):
    """Support rate per arm and the EGAR discordant pairs, from the judge log."""
    rates, pairs = {}, []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            m = re.match(r"(\S+)\s+n=(\d+)\s+支持=(\d+)\s+不支持=(\d+)\s+ERR=(\d+)\s+支持率=(\d+\.\d+)", line)
            if m:
                rates[m.group(1)] = (int(m.group(3)), int(m.group(2)), float(m.group(6)))
            m = re.match(r"EGAR vs (\S+)\s+(\d+)\s*/\s*(\d+)", line)
            if m:
                pairs.append((m.group(1), int(m.group(2)), int(m.group(3))))
    return rates, pairs


def main():
    with open(os.path.join(CMP, "fact_families.json"), encoding="utf-8") as fh:
        fams = {r["qa_id"]: r for r in json.load(fh)}
    with open(os.path.join(CMP, "subset120.txt"), encoding="utf-8") as fh:
        ids = [x.strip() for x in fh if x.strip()]

    cov = collect(fams)

    print("Coverage over the shared %d questions, first %d chunks" % (len(ids), TOP))
    for m in ["EGAR", "KGRAG+rr", "LightRAG+rr", "HippoRAG2+rr", "IRCoT", "S2G-RAG", "SetR", "Initial"]:
        v = [cov[q][m] for q in ids if cov[q].get(m) is not None]
        print("  %-14s n=%3d  coverage=%6.2f" % (m, len(v), 100 * statistics.mean(v)))

    print("\nPaired bootstrap against the three reranked baselines, Holm over three")
    rows = []
    for m in ["KGRAG+rr", "LightRAG+rr", "HippoRAG2+rr"]:
        a, b = paired(cov, ids, m)
        obs, p, lo, hi = bootstrap(a, b)
        rows.append([m, obs, p, lo, hi, len(a)])
    adj = holm([r[2] for r in rows])
    for (m, obs, p, lo, hi, n), pa in zip(rows, adj):
        print("  %-14s n=%3d  diff=%+6.2f pp  ci95=[%+.2f, %+.2f]  p=%.4f  holm=%.4f"
              % (m, n, 100 * obs, 100 * lo, 100 * hi, p, pa))

    print("\nSecondary comparisons")
    for m in ["IRCoT", "Initial"]:
        a, b = paired(cov, ids, m)
        obs, p, lo, hi = bootstrap(a, b)
        print("  %-14s n=%3d  diff=%+6.2f pp  ci95=[%+.2f, %+.2f]  p=%.4f"
              % (m, len(a), 100 * obs, 100 * lo, 100 * hi, p))

    rates, pairs = strict_counts(os.path.join(CMP, "strict_support.log"))
    if rates:
        print("\nStrict support, judged from the five returned chunks")
        for arm in ["Initial", "EGAR", "IRCoT", "S2G-RAG", "SetR"]:
            if arm in rates:
                hit, n, rate = rates[arm]
                print("  %-9s n=%3d  supported=%3d  rate=%.4f" % (arm, n, hit, rate))
        print("  exact McNemar of the discordant pairs against EGAR")
        for arm, better, worse in pairs:
            print("    %-9s better=%2d  worse=%2d  p=%.4f" % (arm, better, worse, mcnemar(better, worse)))

    with open(os.path.join(CMP, "paired_tests.json"), "w", encoding="utf-8") as fh:
        json.dump({"coverage_holm": [
            {"method": m, "diff_pp": round(100 * o, 2), "ci95_pp": [round(float(100 * lo), 2), round(float(100 * hi), 2)],
             "p_raw": round(p, 4), "p_holm": round(a, 4)}
            for (m, o, p, lo, hi, n), a in zip(rows, adj)]},
            fh, ensure_ascii=False, indent=1)
    print("\nwrote comparison/paired_tests.json")


if __name__ == "__main__":
    main()
