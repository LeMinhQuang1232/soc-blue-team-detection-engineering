# Misses, Tuning, and Retest

## Preserved Misses

The selected runs below retain their original missed outcomes with the findings identifying which detection conditions were not met.

| Selected run | Target | Finding |
|---|---|---|
| `S1_E1_20261114T155210Z` | S1 | Port diversity reached 4 but the peak deny count was 8 against a threshold of 22 with differences in both timing and volume. |
| `S2_E1_20261116T134904Z` | S2 | The slow authentication sequence across multiple users did not reach 5 failures within the detection window. |
| `S2_A2_20261115T061352Z` | S2_CHAIN | S2 component activity was present but the complete chain detection required by `S2_CHAIN` was not produced. |
| `S4_E1_20261119T134433Z` | S4 | The receiver reconstructed the payload but the maximum DNS label length of 20 remained below B0's threshold of 44. |

Successful development runs can demonstrate that a detection is feasible but they do not replace the evidence or outcome of a different test. Each original missed run therefore retains its FN classification even when a later run successfully detects the behavior.

## S4 Controlled Threshold Change

The S4 retest changed only `dns_max_label` reducing its value from 44 in B0 to 20 in B1 while keeping the remaining DNS feature thresholds unchanged. The receiver outputs before and after tuning show 164 fragments and the same checksum for the 2,048-byte payload with the retest producing an S4 TP under B1.

<p align="center">
  <img src="../screenshots/11-evaluation/A13-EVAL-03__threshold-diff-and-identical-payload__314.png" alt="Comparison of frozen DNS thresholds and matching reconstructed payload">
</p>

<p align="center"><strong>Figure 314. Frozen threshold comparison and matched payload.</strong></p>

The comparison isolates the recorded threshold change and confirms that the retest reproduced the known payload supporting detection of the shorter-label variant under B1. Because this was a retest of a known variant without a normal B1 population, it does not provide an independent holdout result or establish performance on normal traffic under the tuned baseline.

Before considering B1 for broader deployment, evaluate independent normal traffic and additional unseen attack variants then compare precision, recall and FPR within that baseline. Keep B0 frozen and preserve its historical outcomes under the thresholds originally used rather than recalculating them as though the tuned setting had been present.

## Improvements Supported by the Gaps

- **S1 and S2:** Evaluate longer aggregation windows or complementary features against normal traffic, documenting the tradeoffs introduced by more sensitive detection settings.

- **S2_CHAIN and S6:** Retain explicit missing-stage diagnostics alongside checks on source quality and clock bounds so that campaign outcomes depend on the required evidence rather than nearby alerts alone.

- **S5:** Validate the required response-size fields and expand independent control and test coverage while keeping Windows account, HTTP actor and source-IP identities distinct.

- **Operations:** When adapting the finite lab runner into a continuous service, persist campaign state and reconcile the ownership of response actions so that ongoing processing can account for existing containment.

[Evaluation overview](README.md) · [S4 analysis](../scenarios/s4-dns-behavior.md)
