# Evaluation of the Selected Runs

## Unit of Evaluation

One run is evaluated against its declared **focus**, independently of other component detections. `behavior_confirmed` and the saved telemetry-error flag are retained. The selected 18 runs all have confirmed behavior and `telemetry_error=false`; that flag is a saved validity assessment, not proof of perfect capture.

The table is recomputed from [selected-runs.json](data/selected-runs.json), a field-selected export of the SOC backup. It is not a fresh execution of historical attacks. Raw archives remain private. Original run/ground-truth/analysis/evaluation hashes accompany each exported row.

**B0** = `B-e023699cb9732ae9`; **B1** = `B-S4E1-CAND-20261119T141025Z`.

## Metrics by Focus, Purpose and Baseline

| Focus | Purpose | Baseline | Runs | TP | FP | FN | TN | Precision | Recall | F1 | FPR |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S1 | test | B0 | 3 | 1 | 0 | 1 | 1 | 1.000 | 0.500 | 0.667 | 0.000 |
| S2 | test | B0 | 3 | 1 | 0 | 1 | 1 | 1.000 | 0.500 | 0.667 | 0.000 |
| S2_CHAIN | test | B0 | 1 | 0 | 0 | 1 | 0 | N/A | 0.000 | 0.000 | N/A |
| S3 | test | B0 | 2 | 1 | 0 | 0 | 1 | 1.000 | 1.000 | 1.000 | 0.000 |
| S4 | test | B1 | 1 | 1 | 0 | 0 | 0 | 1.000 | 1.000 | 1.000 | N/A |
| S4 | test | B0 | 3 | 1 | 0 | 1 | 1 | 1.000 | 0.500 | 0.667 | 0.000 |
| S5 | test | B0 | 1 | 1 | 0 | 0 | 0 | 1.000 | 1.000 | 1.000 | N/A |
| S5 | validation | B0 | 2 | 0 | 0 | 0 | 2 | N/A | N/A | N/A | 0.000 |
| S6 | test | B0 | 2 | 1 | 0 | 0 | 1 | 1.000 | 1.000 | 1.000 | 0.000 |

Precision = TP/(TP+FP); recall = TP/(TP+FN); F1 = 2TP/(2TP+FP+FN); FPR = FP/(FP+TN). A zero denominator is **N/A**, not zero or 100%. In particular, the positive-only S5 test has no measured test FPR. Its two negative controls are validation runs.

F1 is computed directly from the counts here: the FN-only S2_CHAIN group is 0.000. The historical evaluator printed null for that group because its precision was undefined; the underlying counts and outcome are unchanged.

The B0 S1/S2/S4 groups each have one TP, one FN and one TN. The selected S2_CHAIN test is missed despite component activity. S4 B1 is a known-variant retest with no selected normal B1 run. These groups should not be pooled into a headline accuracy that hides their different purposes and baselines.


![Selected run inventory and grouped evaluation output](../screenshots/11-evaluation/A13-EVAL-02__selected-18-runs-and-grouped-metrics-a__309.png)

**Figure 309. Selected run inventory and grouped evaluation output.**

The archived selection lists the run identities used for this review. The public JSON/CSV preserve the corresponding labels and outcomes. Screenshots may also include auxiliary development runs; those images are linked in the evidence index but are not silently added to this table.

## Reproduce the Tables

From this project directory:

```bash
python3 evaluation/summarize.py
python3 evaluation/summarize.py --format csv
python3 -m unittest discover -s src/runner -p test_runner.py -v
```

The first two commands need only the public JSON and Python's standard library. The recovered runner tests require Linux (`fcntl`) and exercise normalization/correlation/policy logic with fixtures; they do not execute an end-to-end live network experiment.

* [All 18 selected runs, CSV](data/selected-runs.csv)
* [Machine-readable grouped metrics](data/grouped-metrics.json)
* [Misses and tuning](tuning-and-misses.md)
* [Timing and coverage limits](measurement-notes.md)
* [Source provenance](data/source-provenance.json)
* [Publication checks](publication-checks.md)

[Back to the project overview](../README.md).
