# Scenario Catalogue

These pages describe the experiments that were actually recorded. Run IDs distinguish the selected evaluation set from auxiliary development checks and current configuration reviews. A component alert does not automatically satisfy a campaign target.

| Scenario | Question | Selected outcome |
|---|---|---|
| [S1: reconnaissance](s1-reconnaissance.md) | Can denied port fan-out followed by permitted service access be linked? | TP, TN, and a slow/lower-volume FN |
| [S2: SSH authentication](s2-ssh-authentication.md) | Are failure bursts detected, and can a seeded login be joined to impact/FIM? | S2 TP/TN/FN; separate S2_CHAIN test FN |
| [S3: ownership violation](s3-object-authorization.md) | Did a non-owner actually change a protected record? | TP and safe-profile TN |
| [S4: DNS behavior](s4-dns-behavior.md) | Do several DNS features identify synthetic fragment queries? | TP/TN/FN on B0; known-variant TP on B1 |
| [S5: upload and beacon](s5-upload-and-beacon.md) | Can a safe upload mismatch be linked to another actor's periodic requests on the same host? | One positive test; two negative validation controls |
| [S6: campaign](s6-multistage-campaign.md) | Does the required reconnaissance → credential/impact → web-abuse sequence complete? | Campaign TP and campaign TN |

Start with the [run workflow](../docs/run-workflow.md), [baseline rules](../docs/detection-engine.md), and [grouped evaluation](../evaluation/README.md). Response is enabled only when the run policy permits it. The scenario descriptions do not require repeating attacks to read the published evidence.

[Back to the project overview](../README.md).
