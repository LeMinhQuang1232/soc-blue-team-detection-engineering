# Scenario Catalogue

This catalogue covers the 6 A13 scenarios recorded in the project with run IDs distinguishing the selected evaluation runs from auxiliary development checks and current configuration reviews. Campaign outcomes depend on the complete sequence required by the target so an individual component alert does not automatically count as a successful campaign detection.

| Scenario | Investigation question | Selected results |
|---|---|---|
| [S1: Reconnaissance](s1-reconnaissance.md) | Can denied attempts across multiple ports be linked to subsequent permitted service access? | TP and TN with an FN for the slower, lower-volume variant |
| [S2: SSH Authentication](s2-ssh-authentication.md) | Can SSH failure bursts be detected and a seeded login linked to file impact and FIM evidence? | TP, TN and FN for S2 with an FN for the separate `S2_CHAIN` test |
| [S3: Ownership Violation](s3-object-authorization.md) | Did a non-owner actually modify a protected record? | TP and a TN under the safe application profile |
| [S4: DNS Behavior](s4-dns-behavior.md) | Can combined DNS features identify queries carrying synthetic payload fragments? | TP, TN and FN under B0 followed by a known-variant TP retest under B1 |
| [S5: Upload and Beacon](s5-upload-and-beacon.md) | Can a harmless upload mismatch be linked to another actor's periodic requests from the same host? | One positive test and two negative validation controls |
| [S6: Multistage Campaign](s6-multistage-campaign.md) | Does the campaign complete the required sequence from reconnaissance through the credential and file-impact stage to web abuse? | TP and TN for the campaign target |

Read the [run workflow](../docs/run-workflow.md) for execution steps, the [detection and baseline rules](../docs/detection-engine.md) for the conditions applied to each scenario and the [grouped evaluation](../evaluation/README.md) for the recorded outcomes. Response actions are enabled only when permitted by the run policy while the published evidence can be reviewed without repeating the experiments.

[Back to the project overview](../README.md).
