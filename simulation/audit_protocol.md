# Independent audit protocol (30 patents)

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
