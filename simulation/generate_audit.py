# -*- coding: utf-8 -*-
"""
Independent audit protocol for reviewer point 4:
sample 30 patents that were not used in method development, let two people
judge independently, and check the two error classes named by the reviewer,
namely a field filled although the text never states it (false positive) and
a field left empty although the text states it (false negative).

Method development here means the 16 patents whose full extractions are kept
under units/FULL, which include the running case, the second case, the five
ablation patents and the 16-patent availability set. They are excluded.
"""
import io, csv, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# 16 patents used for method development (units/FULL)
EXCLUDED = {
    "CN109175655B", "CN109519353B", "CN110758645B", "CN111762284B",
    "CN115055542B", "CN115056114B", "CN116767425B", "CN117300951B",
    "CN117802987B", "CN118306539B", "CN119018783B", "CN119159274B",
    "CN119703578B", "CN119840782B", "CN119927519B", "CN220951301U",
}

# four synthesis fields, pattern column order in gap_strata.csv
FIELDS = [
    ("joint", "n_joint", "joint type"),
    ("dim", "n_dim", "dimension"),
    ("driver", "m_act", "driver"),
    ("timing", "timing", "timing"),
]

SEED = 20261209


def main():
    src = os.path.join(ROOT, "gap_strata.csv")
    rows = list(csv.DictReader(io.open(src, encoding="utf-8-sig")))
    pool = [r for r in rows if not any(r["patent"].startswith(pid) for pid in EXCLUDED)]

    layers = {}
    for r in pool:
        layers.setdefault(r["layer"], []).append(r)

    rng = random.Random(SEED)
    # L1 has only two left after exclusion, take both; L2 and L3 sampled.
    take = {"L1": 2, "L2": 8, "L3": 20}
    sample = []
    for layer in ("L1", "L2", "L3"):
        candidates = layers.get(layer, [])
        n = min(take[layer], len(candidates))
        chosen = rng.sample(candidates, n) if n < len(candidates) else candidates[:]
        chosen.sort(key=lambda r: r["patent"])
        sample.extend(chosen)

    sample.sort(key=lambda r: r["patent"])

    # ---- 1. sample manifest ----
    out1 = os.path.join(HERE, "audit_sample_30.csv")
    with io.open(out1, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["no", "patent", "layer", "pattern",
                    "n_joint", "n_dim", "n_driver", "n_timing", "n_gap"])
        for i, r in enumerate(sample, 1):
            w.writerow([i, r["patent"], r["layer"], r["pattern"],
                        r["n_joint"], r["n_dim"], r["m_act"], r["timing"], r["n_gap"]])

    # ---- 2. two-reviewer checklist template ----
    out2 = os.path.join(HERE, "audit_checklist_template.csv")
    with io.open(out2, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["patent", "field", "system_value", "evidence_span",
                    "reviewer_A", "reviewer_B", "agreement", "adjudicated"])
        for r in sample:
            for key, _, label in FIELDS:
                w.writerow([r["patent"], label, "", "",
                            "", "", "", ""])

    # ---- 3. protocol ----
    out3 = os.path.join(HERE, "audit_protocol.md")
    protocol = """# Independent audit protocol (30 patents)

## Purpose
Check the two error classes the reviewer named on a set of patents that did
not participate in method development, and report the two rates separately.

## Sample
30 patents drawn by stratified sampling from the 66 device patents after
removing the 16 patents used for method development, with a fixed seed
20261209. Strata are L1 all four fields present, L2 exactly one missing,
L3 two or more missing. L1 contributes 2, L2 contributes 8 and L3
contributes 20. The manifest is audit_sample_30.csv.

## Material for each reviewer
- the patent text (claim and description),
- the system extraction for that patent (fields with their evidence spans),
- the checklist audit_checklist_template.csv.

## The two error classes
- FP, false positive, the system fills a field although the text never states it.
- FN, false negative, the text states a field although the system left it empty.
- OK, the system and the text agree on whether the field is present.

## Procedure
1. Two reviewers work independently and blind to each other.
2. For each of the four synthesis fields, namely joint type, dimension, driver
   and timing, each reviewer writes FP, FN or OK.
3. Count FP and FN over the 30 patents and over each field separately.
4. Disagreements are adjudicated by a third person who read neither sheet.
5. Report the FP rate and the FN rate per field, not a single combined number.

## Expected use in the paper
The two rates replace the loose adjacency of 0.761 and 1.00, which measured
reproducibility and the single-case recall, not correctness over the corpus.
"""
    io.open(out3, "w", encoding="utf-8", newline="").write(protocol)

    # summary
    from collections import Counter
    cnt = Counter(r["layer"] for r in sample)
    print("saved", os.path.basename(out1), "|", os.path.basename(out2), "|", os.path.basename(out3))
    print("pool after exclusion:", len(pool), "| sample:", len(sample),
          "| layers:", dict(cnt))
    print("excluded (method development):", len(EXCLUDED))


if __name__ == "__main__":
    main()
