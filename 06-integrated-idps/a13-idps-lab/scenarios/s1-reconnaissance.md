# S1 — Reconnaissance Followed by Service Access

## Behavior and Detection

The Windows endpoint probes DMZ ports through pfSense under the `DEFAULT` profile then sends a permitted HTTP or DNS request to the same target. The anomaly condition requires at least **4 distinct denied destination ports** and **22 denied events** within a 60-second window while the complete S1 incident also requires subsequent permitted service activity within the 600-second campaign window.

This rule links 2 observations for the fixed lab source and target: denied port fan-out followed by permitted service access. A deny burst alone provides a reconnaissance signal while an HTTP `200` response alone can represent ordinary application access so the incident depends on the relationship between these observations.

## Positive Run

The positive run `S1_BLOCK_20261118T155546Z` used baseline B0 with response enabled and a configured TTL of 120 seconds.

<p align="center">
  <img src="../screenshots/03-s1/A13-S1-02__denied-port-counts__095.png" alt="Denied destination-port observations for the positive S1 run">
</p>

<p align="center"><strong>Figure 095. Denied-port observations for the positive S1 run.</strong></p>

The firewall records provide the denied destination-port counts used to assess the fan-out stage while Suricata on DMZ only observes traffic that reaches its network interface. Probes dropped by pfSense before forwarding therefore require firewall-side evidence rather than independent confirmation from the DMZ sensor.

<p align="center">
  <img src="../screenshots/03-s1/A13-S1-03__saved-correlated-incident__100.png" alt="Saved S1 incident with references to its supporting evidence">
</p>

<p align="center"><strong>Figure 100. S1 incident and its linked evidence.</strong></p>

The saved incident links the qualifying deny sequence with subsequent permitted service activity and is evaluated as a TP with a saved latency of **31.146 seconds** from `ATTACK_START` to the emission of the target detection. This detection result does not independently verify containment which must be assessed separately through PF observations and fresh client connections.

## Normal Control and Miss

The selected normal control, `S1_N2_FINAL4_20261126T032520Z`, includes 30 successful health requests and observed benign DNS activity without satisfying the S1 conditions resulting in a TN evaluation.

The variant `S1_E1_20261114T155210Z` was confirmed as executed but evaluated as FN with 8 port attempts spaced approximately 15 seconds apart across a recorded span of **130.054 seconds**. The full run contained 8 destination ports and 16 denies while the peak 60-second feature window contained 4 ports and 8 denies.

<p align="center">
  <img src="../screenshots/03-s1/A13-S1-05__slow-scan-window-features__108.png" alt="Window features recorded for the missed S1 variant">
</p>

<p align="center"><strong>Figure 108. Window features in the missed S1 variant.</strong></p>

The window reaches the required port diversity of 4 but its deny count remains below 22, explaining why the anomaly condition was not satisfied under B0. Since both timing and total event volume differ from the positive case, this comparison does not isolate scanning speed as the sole cause of the miss.

## Interpretation

The results demonstrate a behavioral rule with explicit thresholds and observation windows while leaving universal scan coverage and production false-positive rates outside the scope of this evaluation. Longer aggregation or alternative evidence could be evaluated to address the miss but any threshold change requires a new baseline and normal controls while preserving the original run's FN outcome.

[All S1 screenshots](../screenshots/03-s1/README.md) · [Metrics](../evaluation/README.md) · [Containment](../docs/active-response.md)
