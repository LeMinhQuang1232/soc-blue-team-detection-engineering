# S1 — Reconnaissance Followed by Service Access

## Behavior and Detection

The Windows endpoint probes DMZ ports across pfSense. Under `DEFAULT`, denied connections establish fan-out; an allowed HTTP or DNS request then supplies a later service observation. The anomaly gate requires both at least **four distinct denied destination ports** and **22 denies** in a 60-second window. The S1 incident additionally requires the later permitted service within the 600-second campaign window.

This is a constrained lab sequence. A deny burst alone is a signal, and an HTTP 200 alone is ordinary application access. The incident joins those observations for the fixed lab source and target.

## Positive Run

`S1_BLOCK_20261118T155546Z` used B0 and allowed response with TTL 120 seconds.


![Denied-port observations for the positive S1 run](../screenshots/03-s1/A13-S1-02__denied-port-counts__095.png)

**Figure 095. Denied-port observations for the positive S1 run.**

The firewall-derived counts preserve the denied destinations seen during this run. They support the fan-out stage from the firewall side; DMZ Suricata cannot independently record connections that pfSense dropped before delivery.


![S1 incident and its linked evidence](../screenshots/03-s1/A13-S1-03__saved-correlated-incident__100.png)

**Figure 100. S1 incident and its linked evidence.**

The saved incident links the qualifying deny sequence to subsequent permitted service activity. The evaluation records TP, with 31.146 seconds from ATTACK_START to emitted target detection. The response result must be checked separately against PF and fresh connections.

## Normal Control and Miss

`S1_N2_FINAL4_20261126T032520Z` is the selected normal control. Thirty successful health requests and observed benign DNS did not satisfy S1; it was evaluated TN.

The selected variant `S1_E1_20261114T155210Z` was confirmed as executed but evaluated FN. Eight port attempts were spaced approximately 15 seconds apart over 130.054 seconds. The whole run had eight destination ports and sixteen denies, while the peak 60-second feature had four ports and eight denies.


![Window features in the missed S1 variant](../screenshots/03-s1/A13-S1-05__slow-scan-window-features__108.png)

**Figure 108. Window features in the missed S1 variant.**

The port-diversity gate reaches four, but the deny count remains below 22. This explains the saved miss under B0. Both timing and total volume differ from the positive case, so the evidence does not isolate scanning speed as the only cause.

## Interpretation

The detector demonstrates one behavioral rule with an explicit window. It does not establish universal scan coverage or a production false-positive rate. Longer aggregation or alternative evidence could address this miss, but changing the threshold requires a new baseline and normal controls rather than retroactively relabeling this run.

[All S1 screenshots](../screenshots/03-s1/README.md) · [Metrics](../evaluation/README.md) · [Containment](../docs/active-response.md)
