# Evaluation of the Selected Runs

## Unit of Evaluation

Each run is evaluated against its declared **focus** so detections for other components do not automatically change the outcome assigned to that target. The evaluation also retains `behavior_confirmed` and the saved telemetry-error flag with all 18 selected runs recording confirmed behavior and `telemetry_error=false`. This flag represents the saved assessment of run validity rather than a guarantee that every event was captured.

The table is calculated from [selected-runs.json](data/selected-runs.json) which contains selected fields exported from the SOC evidence backup rather than results from a new execution of the historical attacks. Each exported row includes the original hashes for its associated run, ground-truth, analysis and evaluation files while the raw archives remain private.

The baseline identifiers used in this evaluation are **B0** (`B-e023699cb9732ae9`) and **B1** (`B-S4E1-CAND-20261119T141025Z`).

## Metrics by Focus, Purpose, and Baseline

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

Precision is calculated as `TP / (TP + FP)` and recall as `TP / (TP + FN)` while F1 uses `2TP / (2TP + FP + FN)` and the false-positive rate uses `FP / (FP + TN)`. Whenever a denominator is zero, the corresponding metric is reported as **N/A** rather than zero or 100%.

The positive-only S5 test therefore has no measured test FPR while its 2 negative controls belong to the separate validation group and should remain identified as such.

For the FN-only `S2_CHAIN` group, calculating F1 directly from the counts produces `0.000` whereas the historical evaluator reported `null` because the group's precision was undefined. This difference concerns the presentation of F1 and does not change the underlying counts or the recorded missed outcome.

The B0 groups for S1, S2 and S4 each contain 1 TP, 1 FN and 1 TN while the selected `S2_CHAIN` test remains a miss despite the presence of component activity. The S4 result under B1 is a retest of a known variant with no normal B1 run included in the selected set. These results remain grouped by focus, purpose and baseline so that a single headline accuracy does not conceal their different evaluation conditions.

<p align="center">
  <img src="../screenshots/11-evaluation/A13-EVAL-02__selected-18-runs-and-grouped-metrics-a__309.png" alt="Inventory of the 18 selected runs and grouped evaluation output">
</p>

<p align="center"><strong>Figure 309. Selected run inventory and grouped evaluation output.</strong></p>

The archived inventory identifies the runs selected for this review while the public JSON and CSV files preserve their corresponding labels and outcomes. Some screenshots also contain auxiliary development runs which remain linked in the evidence index without being added to the evaluation table.

## Reproduce the Tables

Run the following commands from the project directory to generate the grouped summary and CSV output then execute the recovered runner tests:

```bash
python3 evaluation/summarize.py
python3 evaluation/summarize.py --format csv
python3 -m unittest discover -s src/runner -p test_runner.py -v
```

The first 2 commands generate the summary tables from the public JSON export using only Python's standard library. The recovered runner tests require Linux to support their `fcntl` dependency and use predefined test data to validate normalization, correlation and policy logic without running a live end-to-end network experiment.

The supporting files provide the individual outcomes, grouped metrics and interpretation notes:

- [All 18 selected runs, CSV](data/selected-runs.csv)
- [Machine-readable grouped metrics](data/grouped-metrics.json)
- [Misses and tuning](tuning-and-misses.md)
- [Timing and coverage limits](measurement-notes.md)
- [Source provenance](data/source-provenance.json)
- [Publication checks](publication-checks.md)

[Back to the project overview](../README.md).
