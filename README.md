# Claim2CAD

Code and data for the paper *Claim2CAD: Turning patent claims into CAD models a kernel can check* (submitted to Computer-Aided Design).

The paper turns the output unit of patent knowledge acquisition from a retrieved passage into a **configuration unit**: a component-joint graph in which every joint carries seven fields, namely the endpoint pair, the joint type, the axis, the layer, the driver, the event condition and the quantities the text leaves unstated. Every field is bound to the evidence span that supports it, and the fields without a span stay empty instead of being imputed. Three computations become available on that graph: the event angle of a claimed simultaneity, the idle stroke that enforces an order when phase cannot, and the layer assignment of swept envelopes.

## Repository layout

```
gap_strata.py             four-field evidence strata over the 66 device patents, writes gap_strata.csv
case2_vacuum.py           vacuum-hold quantification of the second case, writes case2_vacuum.csv
stat_tests.py             coverage table, paired bootstrap intervals and Holm corrections of Section 6.5
comparison/               the collection outputs behind Section 6.5, the fact families, the shared
                          question ids and the ranked chunks of every arm
units/                    extracted configuration units (JSON)
  FULL/                   16 patents used for method development
  A_F1/ ... A_F7/         seven-field ablation, six patents per suppressed field
patents/                  plain-text claim sets and full texts of the 66 device patents
figures/                  the ten figures of the paper, one file per figure, named as the drawing script writes them
simulation/               solver and figure scripts, with the tables and STEP exports they produce
  step/                   the reconstructed assemblies of Section 5.6, as STEP
```

## Reproducing the numbers

The numbers in Sections 5 and 6 come from two places: the claim-level extractions under `units/`, and the planar kinematics of the mooring case.

Kinematics and the 42.5 degree gap, from inside `simulation/`:

```
python mooring_kinematics.py     # writes kinematics.csv, scenario.csv, fig_mechanism.svg, fig_timing.svg
python control_arm.py            # the reviewer control arm, writes control_arm.csv
```

Evidence strata and the independent audit, from the repository root:

```
python gap_strata.py             # reads simulation/scan_v3.csv, writes gap_strata.csv
python generate_audit.py         # stratified 30-patent sample, writes audit_sample_30.csv and the checklist
python chain_count_check.py      # chain and drive counts against claim_readthrough_15.csv
python stat_tests.py             # coverage, paired bootstrap and strict support of Section 6.5, writes comparison/paired_tests.json
```

`stat_tests.py` reads nothing outside `comparison/`. It prints the coverage of the seven arms over the shared 120 questions, the paired difference and its interval against the three reranked baselines with a Holm correction, the two secondary comparisons against the retrieval-only arms, and the strict-support counts with an exact McNemar test on the discordant pairs. The coverage of the case arm reproduces at 83.77, the difference against the initial retrieval at 4.91 points with an interval from 2.21 to 8.05, and every Holm-adjusted value against the three reranked baselines at 1.00, which are the figures of Section 6.5.

`claim_readthrough_15.csv` is the hand reading of fifteen claims quoted in Section 6.1. It gives, per document, the subject type, the drives, the chain count, whether one input reaches several outputs, the simultaneity class and whether an order conflict exists. `chain_count_check.py` replays the comparison of that reading with the extracted graphs under the two operational readings of the chain rule, and reproduces the counts stated in Section 6.1, namely eight exact drive counts and six or five exact chain counts over the fourteen documents that parse.

`double_annotation_8.csv` holds the eight-patent annotation at the level the paper reports, one row per patent, with the joint count of each reading, the shared endpoint pairs, the size of the extracted joint set, the joint-set precision, recall and F1 of each reading against that set, and the document-level drive and chain counts. The agreement figures of Section 6.1, namely the joint-set F1 of about 0.5 pooled, the drive count agreeing on six of the eight and the chain count on none, can be recomputed from this file and from `../units/FULL`.

The second case, also from the root:

```
python case2_vacuum.py           # writes case2_vacuum.csv
```

Figures, from inside `simulation/`:

```
python make_figs.py              # Fig. 2, 4, 5, 6 and 8
python make_figs_novelty.py      # Fig. 3, 7 and 10
python make_fig_case2.py         # Fig. 9
python make_fig11_cad.py         # the CAD renders behind Fig. 7
python make_poses_cad.py         # the pose renders behind Fig. 4 and the locking head of Fig. 5
```

The figure files keep the numbering of the drawing scripts, so the map from the paper to `figures/` is given here.

| Figure | File | Drawn by |
|---|---|---|
| Fig. 1 | fig1_framework.png | drawn by the authors, not generated by a script |
| Fig. 2 | fig4_graph.png | make_figs.py |
| Fig. 3 | fig11_repcontrast.png | make_figs_novelty.py |
| Fig. 4 | fig5_poses.png | make_figs.py, poses rendered by make_poses_cad.py |
| Fig. 5 | fig7_idle.png | make_figs.py, locking head rendered by make_poses_cad.py |
| Fig. 6 | fig8_clearance.png | make_figs.py |
| Fig. 7 | fig12_mechevol.png | make_fig11_cad.py for the renders, make_figs_novelty.py for the composition |
| Fig. 8 | fig9_compare.png | make_figs.py |
| Fig. 9 | fig13_case2.png | make_fig_case2.py |
| Fig. 10 | fig10_capability.png | make_figs_novelty.py |

The CAD scripts (`make_fig11_cad.py`, `make_poses_cad.py`, `assembly_3d.py`, `n1_assembly.py`, `render_vtk.py`) additionally need CadQuery and VTK. The kinematic and figure scripts need only the standard library plus matplotlib, numpy and Pillow, and `stat_tests.py` needs numpy alone, since every input it reads is under `comparison/`.

## Data

- `simulation/kinematics.csv` — crank angle against rack stroke, plate angle and guide travel for the case.
- `simulation/scenario.csv` — the release, press and gap values of the reconstruction.
- `simulation/scan_v3.csv` — the 110-patent scan, 66 of which are device patents.
- `simulation/clearance.csv` — minimum distance over 8 configurations and 15 part pairs.
- `simulation/n1_clearance.csv` — the same scan for the redesigned N1 head.
- `simulation/sensitivity.csv` — the 28 single-parameter perturbations and the gap they leave.
- `simulation/ratchet_check.csv` — the four ratchet checks at 50 kN.
- `simulation/n1_v2_design.csv` — sealing stroke, arc-rack radius and lock segment of the N1 head.
- `gap_strata.csv` — per-patent four-field availability and the L1/L2/L3 strata.
- `claim_readthrough_15.csv` — the 15-patent claim read-through, one row per patent.
- `extraction_stability_66.csv` — run-to-run edge-set consistency over the 66 patents.
- `comparison/subset120.txt` — the shared 120 question ids of the acquisition experiment.
- `comparison/fact_families.json` — the required fact families per question, with the source chunks that satisfy each family, which is the gold set behind the coverage measure.
- `comparison/egar_policy_results.jsonl` — the ranked chunks of the case arm and of the initial retrieval it shares an engine with, 120 questions each.
- `comparison/three_rr.jsonl` — the same questions through the three knowledge-graph baselines under a common reranker.
- `comparison/baseline_policy_results.jsonl` — the ranked chunks of IRCoT, S2G-RAG and SetR.
- `comparison/strict_120.json` and `comparison/strict_three_120_rr.json` — the strict-support verdicts of the retrieval arms, per question.
- `comparison/strict_support.log` — the judging run that produced the strict-support rates of Section 6.5, with the discordant pairs against the case arm.
- `comparison/strict_judge.py` — the judge that produced those verdicts, a model call over the five returned chunks with the prompt it used.
- `comparison/paired_tests.json` — the paired differences, intervals and Holm values written by `stat_tests.py`.
- `units/FULL/*.json` — the full seven-field extractions of the 16 method-development patents.
- `units/A_F*/*.json` — the seven-field ablation, one field suppressed at a time.
- `simulation/step/*.step` — the reconstructed assemblies at the crank angles used in Section 5.6.
- `patents/claims/*.txt` — claim sets of the 66 device patents, one file per publication number.
- `patents/fulltext/*.txt` — the complete documents of the same 66 patents (bibliographic page, claims, description).
- `patents/index.csv` — publication number, role in the study and claim length of each patent (`development` for the 14 of the method set that are not cases, `case-mooring` and `case-vacuum` for the two worked examples, `corpus` for the remaining 50).

## Language of the data

File names, table headers, table values and this documentation are in English. The patents themselves are Chinese publications, so two things stay in the source language. The claim and full-text files under `patents/` are the published documents, unaltered apart from the removal of page furniture. The `text`, `basis` and `name` fields inside `units/*.json` quote the sentence or the part name as it appears in the patent, because they are the evidence span a reader has to be able to find again. Nothing in those strings was translated or paraphrased.

## Dependencies

```
matplotlib
numpy
Pillow
cadquery     # CAD scripts only
vtk          # CAD scripts only
```

Python 3.8 or newer. `python-docx` is not needed here, it is only used by the manuscript build script which is kept out of this archive.

## Citation

Citation details will be added once the manuscript is published.

## License

MIT, see LICENSE.
