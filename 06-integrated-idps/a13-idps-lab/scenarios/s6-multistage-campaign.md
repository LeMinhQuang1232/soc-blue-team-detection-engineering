# S6 — Multistage Campaign and Bounded Containment

## Required Sequence

`CHAIN_OBSERVE` permits the controlled stages to become observable and prevents early component containment. The S6 target requires, for the fixed source/asset and within 600 seconds:

1. A qualifying denied-port reconnaissance state.
2. SSH failures followed by accepted `labuser` authentication and a recorded impact file corroborated by matching FIM path/hash.
3. A later non-owner web-record modification satisfying S3.

The runner can additionally require matching campaign markers when configured. The selected positive records **`marker_checked=false`**. Its result must not be described as a mandatory marker-validated chain.

## Positive Campaign

`S6_A1_REDO4_20261125T141419Z` produced S6 TP and an authorized response with TTL 120 seconds. Component incidents are retained beside the campaign incident.


![Recorded transitions for the positive S6 campaign](../screenshots/08-s6/A13-S6-02__compact-ordered-transitions__229.png)

**Figure 229. Recorded transitions for the positive S6 campaign.**

The ordered transitions link reconnaissance, credential/impact evidence, and web abuse. They supply the campaign condition beyond a loose collection of alerts. The saved phase-to-emission latency is 347.792 seconds, which includes the staged campaign rather than measuring one detector function call.


![SSH impact corroborated by DMZ FIM](../screenshots/08-s6/A13-S6-04__credential-stage-file-impact-and-fim__232.png)

**Figure 232. SSH impact corroborated by DMZ FIM.**

The impact path contains this run ID and shares SHA-256 038ea546ae554e6e7c5b4c4f9fba554880191a28a986a3e2972682615f2cd2ff with the FIM observation. FIM does not itself carry a remote-source attribution; the join uses the impact and authentication evidence.

## Negative Control

`S6_N4_SYNCED_20261126T093425Z` is TN for S6 while retaining S2 and S3 component incidents. It has no completed campaign transition sequence. The required recon state and impact/FIM sequence are not established, so the absent campaign incident cannot be attributed exclusively to one missing FIM event.


![Negative S6 review retaining component incidents](../screenshots/10-kibana/A13-KIB-05__negative-component-records-final__287.png)

**Figure 287. Negative S6 review retaining component incidents.**

The view separates component detections from the campaign target. The presence of S2/S3 activity is compatible with S6 TN when the required ordered chain is incomplete; suppressing those components would hide useful observations.

## Response Timeline and Measurement Boundaries

| Observation | UTC on November 25, 2026 |
|---|---|
| ATTACK_START | 14:20:48.476944 |
| Target detection emitted | 14:26:36.269151 |
| Response record | 14:26:37.004343 |
| Planned expiry | 14:28:36.272971 |
| Last sampled table-present checkpoint | 14:28:36.059536 |
| First sampled absent/recovered checkpoint | 14:30:28.857799 |

The 0.735-second detection-to-response-record gap is not an end-to-end enforcement measurement. The last-present/first-absent observations leave a 112.798-second sampling interval; they do not prove that PF retained the entry beyond its planned expiry.

During the historical containment review interval, Manager archives contain five Windows and seventeen DMZ records, plus a DMZ-local `/health` 200. This supports selected telemetry delivery and local service availability during blocking. It does not establish continuous Agent Active status or a complete inventory of every event generated.

[Containment evidence and rollback](../docs/active-response.md) · [All S6 screenshots](../screenshots/08-s6/README.md) · [Measurement notes](../evaluation/measurement-notes.md)
