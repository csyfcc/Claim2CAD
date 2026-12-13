# -*- coding: utf-8 -*-
"""Compare the extracted chain and drive counts with the hand reading of fifteen claims.

The hand reading (claim_readthrough_15.csv) was made against the claim text alone,
before the extraction of those documents was inspected. Two operational readings of
the rule of Section 3.4 are tried:

  A  one chain per driven subgraph of the joint graph, the frame and the passive
     supports removed first
  B  one chain per distinct terminal effector that a drive reaches

Run from the repository root:  python chain_count_check.py
"""
import csv
import json
import re
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FULL = ROOT / "units" / "FULL"


def mark_of(s):
    digits = re.findall(r"\d+", str(s))
    return digits[-1] if digits else None


def graph(o):
    comps = {str(c["mark"]): c for c in o.get("components", [])}
    adj = {m: set() for m in comps}
    for j in o.get("joints", []):
        a, b = mark_of(j.get("src")), mark_of(j.get("dst"))
        if a in adj and b in adj:
            adj[a].add(b)
            adj[b].add(a)
    return comps, adj


def rule_a(o):
    comps, adj = graph(o)
    keep = {m for m, c in comps.items() if (c.get("role") or "") not in ("frame", "passive")}
    seen, driven = set(), 0
    for m in keep:
        if m in seen:
            continue
        stack, grp = [m], []
        seen.add(m)
        while stack:
            cur = stack.pop()
            grp.append(cur)
            for nb in adj[cur]:
                if nb in keep and nb not in seen:
                    seen.add(nb)
                    stack.append(nb)
        if any((comps[x].get("role") or "") == "actuator" for x in grp):
            driven += 1
    return driven


def rule_b(o):
    comps, adj = graph(o)
    outs = set()
    for a, c in comps.items():
        if (c.get("role") or "") != "actuator":
            continue
        dist, q, far = {a: 0}, deque([a]), a
        while q:
            cur = q.popleft()
            if dist[cur] > dist[far]:
                far = cur
            for nb in adj[cur]:
                if nb not in dist:
                    dist[nb] = dist[cur] + 1
                    q.append(nb)
        outs.add(far)
    return len(outs)


def main():
    rows = list(csv.DictReader(open(ROOT / "claim_readthrough_15.csv", encoding="utf-8-sig")))
    print(f"{'patent':14} {'hand':>4} {'A':>3} {'B':>3} {'drives':>6}")
    n = exact_a = exact_b = exact_d = within = 0
    for r in rows:
        f = FULL / (r["patent_id"] + ".json")
        if not f.exists():
            continue
        o = json.loads(f.read_text(encoding="utf-8"))["obj"]
        if not o:
            continue
        hand = int(r["n_chains"])
        a, b = rule_a(o), rule_b(o)
        src = r["power_source"]
        m = re.search(r"(\d+)\s*type", src)
        hand_d = int(m.group(1)) if m else None
        ext_d = sum(1 for c in o["components"] if c.get("role") == "actuator")
        print(f"{r['patent_id']:14} {hand:4d} {a:3d} {b:3d} {hand_d!s:>3}/{ext_d:<3}")
        n += 1
        exact_a += int(a == hand)
        exact_b += int(b == hand)
        exact_d += int(hand_d == ext_d)
        within += int(abs(a - hand) <= 1)
    print(f"\ndocuments {n}: rule A exact {exact_a}, rule B exact {exact_b}, within one {within}")
    print(f"drives exact {exact_d}")


if __name__ == "__main__":
    main()
