# S6 — Multistage Campaign and Bounded Containment

## Required Sequence

The `CHAIN_OBSERVE` profile allows the controlled stages to become observable without component incidents triggering early containment. To produce an S6 incident, the runner must establish the following sequence for the fixed source and asset within a 600-second campaign window:

1. Denied-port observations establish a qualifying reconnaissance state.
2. SSH failures are followed by accepted `labuser` authentication and a recorded file impact corroborated by a matching DMZ FIM path and hash.
3. A later non-owner web-record modification satisfies the S3 conditions.

The runner can also require matching campaign markers when configured, but the selected positive run records **`marker_checked=false`** so its result must not be described as a chain requiring marker validation.

## Positive Campaign

The selected positive run, `S6_A1_REDO4_20261125T141419Z`, produced an S6 TP and an authorized response with a TTL of **120 seconds** while retaining the component incidents alongside the complete campaign incident.

<p align="center">
  <img src="../screenshots/08-s6/A13-S6-02__compact-ordered-transitions__229.png" alt="Ordered reconnaissance, credential-impact, and web-abuse transitions in the positive S6 campaign">
</p>

<p align="center"><strong>Figure 229. Recorded transitions for the positive S6 campaign.</strong></p>

The transitions connect reconnaissance, credential and file-impact evidence and web abuse in the required order, establishing the campaign condition beyond the presence of individual alerts. The saved **347.792-second** phase-to-emission latency includes the staged campaign and therefore does not represent the execution time of a single detector function.

<p align="center">
  <img src="../screenshots/08-s6/A13-S6-04__credential-stage-file-impact-and-fim__232.png" alt="SSH impact record matched with the DMZ FIM path and file hash">
</p>

<p align="center"><strong>Figure 232. SSH impact corroborated by DMZ FIM.</strong></p>

The impact file path contains this run's identifier and its SHA-256, `038ea546ae554e6e7c5b4c4f9fba554880191a28a986a3e2972682615f2cd2ff`, matches the FIM observation. Because FIM does not independently identify the remote source, the correlation uses the companion authentication and impact records to attribute the file change to the SSH stage.

## Negative Control

The selected negative control, `S6_N4_SYNCED_20261126T093425Z`, is evaluated as TN for S6 while retaining S2 and S3 component incidents without a completed campaign transition sequence. Neither the required reconnaissance state nor the required impact/FIM sequence is established, so the absence of an S6 incident cannot be attributed solely to one missing FIM event.

<p align="center">
  <img src="../screenshots/10-kibana/A13-KIB-05__negative-component-records-final__287.png" alt="Negative S6 review showing retained S2 and S3 component incidents">
</p>

<p align="center"><strong>Figure 287. Negative S6 review retaining component incidents.</strong></p>

The view retains useful S2 and S3 observations while separating them from the campaign target, showing how component activity can coexist with an S6 TN when the required ordered chain is incomplete.

## Response Timeline and Measurement Boundaries

| Observation | UTC on November 25, 2026 |
|---|---|
| `ATTACK_START` | `14:20:48.476944` |
| Target detection emitted | `14:26:36.269151` |
| Response record | `14:26:37.004343` |
| Last sampled table-present checkpoint | `14:28:36.059536` |
| Planned expiry | `14:28:36.272971` |
| First sampled absent/recovered checkpoint | `14:30:28.857799` |

The **0.735-second** gap between detection emission and the response record describes the timing of those records rather than an end-to-end measurement of firewall enforcement. Likewise, the **112.798-second** interval between the last table-present sample and the first absent checkpoint leaves the exact removal time unobserved and does not prove that PF retained the entry beyond its planned expiry.

During the historical containment review interval, the Manager archives contain five Windows records and seventeen DMZ records and the review also identifies a DMZ-local `/health` request returning HTTP `200`. These observations support telemetry delivery and local service availability at the recorded times without establishing continuous Agent Active status or complete capture of every event generated during containment.

[Containment evidence and rollback](../docs/active-response.md) · [All S6 screenshots](../screenshots/08-s6/README.md) · [Measurement notes](../evaluation/measurement-notes.md)
