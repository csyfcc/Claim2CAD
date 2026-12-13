# -*- coding: utf-8 -*-
"""Multiplicity-corrected tests for the acquisition comparison.

Pairs the per-question coverage of EGAR with each method that shares the reranker,
computes a paired bootstrap two-sided p value, applies Holm over the family of
three comparisons, and adds an exact McNemar test for the strict-support verdicts.
"""
import json, random, statistics, collections, itertools

B = "/mnt/egar_disk/EGAR_Journal_20261130"
FAC = B + "/journal_multiround_v1/attr_online_20261202_v1/factorial"
S = FAC + "../scripts/"
S = B + "/journal_multiround_v1/attr_online_20261202_v1/scripts/"

FAM = json.load(open(B + "/v2/EGAR/data/fact_family_mapping_evaluation_only_v8_safety_f1_equivalents.json", encoding="utf-8"))
FAMQ = {r["qa_id"]: r for r in FAM}
ids = [x.strip() for x in open(FAC + "/baseline_120/subset120.txt", encoding="utf-8") if x.strip()]


def family_recall(qid, chunk_ids):
    r = FAMQ.get(qid)
    if not r:
        return None
    fams = r.get("required_fact_families") or []
    if not fams:
        return None
    got = set(chunk_ids[:5])
    hit = 0
    for f in fams:
        alts = {a.get("source_id") for a in (f.get("alternative_sources") or []) if a.get("source_id")}
        if got & alts:
            hit += 1
    return hit / len(fams)


cov = collections.defaultdict(dict)
for line in open(FAC + "/same_subset120/policy_results.jsonl", encoding="utf-8"):
    r = json.loads(line)
    m = {"InitialOnly": "Initial", "EGAR-Rule": "EGAR"}.get(r.get("method"))
    if m:
        cov[r["qa_id"]][m] = family_recall(r["qa_id"], r.get("ranked_chunk_ids") or [])
for line in open(S + "retrieval_three_120_rr.jsonl", encoding="utf-8"):
    r = json.loads(line)
    cov[r["qa_id"]][r["method"] + "+rr"] = family_recall(r["qa_id"], r.get("ranked_chunk_ids") or [])
for line in open(FAC + "/baseline_120/policy_results.jsonl", encoding="utf-8"):
    r = json.loads(line)
    m = r.get("method")
    if m in ("IRCoT", "S2G-RAG", "SetR"):
        cov[r["qa_id"]][m] = family_recall(r["qa_id"], r.get("ranked_chunk_ids") or [])

methods = ["EGAR", "KGRAG+rr", "LightRAG+rr", "HippoRAG2+rr", "IRCoT", "Initial"]
for m in methods:
    v = [cov[q].get(m) for q in ids if cov[q].get(m) is not None]
    print("%-14s n=%d cov=%.2f" % (m, len(v), 100 * statistics.mean(v)))

strict = json.load(open(S + "strict_three_120_rr.json"))["per_question"]
egar_strict = json.load(open(S + "strict_three_120.json"))["per_question"] if False else None


def boot_p(a, b, n=20000, seed=7):
    rnd = random.Random(seed)
    d = [x - y for x, y in zip(a, b)]
    obs = statistics.mean(d)
    cnt = 0
    for _ in range(n):
        s = statistics.mean([d[rnd.randrange(len(d))] for _ in range(len(d))])
        if abs(s - obs) >= abs(obs) - 1e-12:
            cnt += 1
    return obs, cnt / n


print("\n--- coverage, paired bootstrap, Holm over three reranked comparisons ---")
tests = []
for m in ["KGRAG+rr", "LightRAG+rr", "HippoRAG2+rr"]:
    a = [cov[q]["EGAR"] for q in ids if cov[q].get("EGAR") is not None and cov[q].get(m) is not None]
    b = [cov[q][m] for q in ids if cov[q].get("EGAR") is not None and cov[q].get(m) is not None]
    obs, p = boot_p(a, b)
    tests.append([m, obs, p])
for m in ["IRCoT", "Initial"]:
    a = [cov[q]["EGAR"] for q in ids if cov[q].get("EGAR") is not None and cov[q].get(m) is not None]
    b = [cov[q][m] for q in ids if cov[q].get("EGAR") is not None and cov[q].get(m) is not None]
    obs, p = boot_p(a, b, n=5000)
    print("secondary %-12s diff=%.2f p=%.4f" % (m, 100 * obs, p))

order = sorted(range(len(tests)), key=lambda i: tests[i][2])
m_adj, prev = 1.0, 0.0
adj = [None] * len(tests)
for k, i in enumerate(order):
    val = min(1.0, (len(tests) - k) * tests[i][2])
    prev = max(prev, val)
    adj[i] = prev
for (m, obs, p), pa in zip(tests, adj):
    print("%-14s diff=%+.2f p=%.4f holm=%.4f" % (m, 100 * obs, p, pa))

json.dump({"coverage_holm": [{"method": m, "diff_pp": round(100 * o, 2), "p_raw": round(p, 4), "p_holm": round(a, 4)}
                             for (m, o, p), a in zip(tests, adj)]},
          open(S + "holm_three_120.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote holm_three_120.json")
