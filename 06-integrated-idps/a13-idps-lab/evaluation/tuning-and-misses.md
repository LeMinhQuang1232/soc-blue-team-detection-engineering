# Misses, Tuning and Retest

## Preserved Misses

| Selected run | Target | Finding |
|---|---|---|
| `S1_E1_20261114T155210Z` | S1 | Port diversity reached four, but peak denies were eight against a gate of 22. Timing and volume both differ. |
| `S2_E1_20261116T134904Z` | S2 | The slow multi-user sequence did not reach the five-failure window gate. |
| `S2_A2_20261115T061352Z` | S2_CHAIN | The stronger chain target was not completed, despite S2 component activity. |
| `S4_E1_20261119T134433Z` | S4 | Maximum DNS label length 20 failed B0's gate of 44 while the payload was reconstructed. |

A missed target is not repaired by showing a different successful run. Development results explain feasibility; the original test keeps its FN cell.

## S4 Controlled Threshold Change

Only `dns_max_label` changed, from 44 in B0 to 20 in B1. The remaining DNS feature gates stayed fixed. The pre/post receiver outputs show 164 fragments and the same 2,048-byte payload checksum. The retest produced S4 TP.


![Frozen threshold comparison and matched payload](../screenshots/11-evaluation/A13-EVAL-03__threshold-diff-and-identical-payload__314.png)

**Figure 314. Frozen threshold comparison and matched payload.**

The comparison isolates the recorded threshold change and verifies that the known payload was reproduced. It supports coverage of the shorter-label variant under B1. It does not supply a fresh holdout result or a normal B1 population.

Before proposing this change for a broader deployment, run independent normal traffic and additional unseen attack variants under B1, then compare precision/recall/FPR within that baseline. Do not modify the frozen B0 file or recompute old outcomes as though the tuned gate existed originally.

## Improvements Supported by the Gaps

* S1/S2: evaluate longer aggregation or complementary features against normal traffic; document the cost of more sensitive thresholds.
* S2_CHAIN/S6: retain explicit missing-stage diagnostics, source quality checks and clock bounds rather than inferring success from nearby alerts.
* S5: validate required size fields and extend independent control/test coverage; keep Windows account, HTTP actor and source-IP identities separate.
* Operations: persist campaign state and reconcile response ownership if converting the finite lab runner into a continuous service.

[Evaluation overview](README.md) · [S4 analysis](../scenarios/s4-dns-behavior.md)
