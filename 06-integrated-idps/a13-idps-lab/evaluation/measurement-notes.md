# Timing, Coverage and Limits

## Distinct Time Measurements

| Measurement | Recorded example | Limit |
|---|---|---|
| Phase → target emission | S6: 347.792 s; S5: 40.859 s | Includes manually staged actions, polling and prerequisites; not function runtime |
| Source upload → last app beacon | S5: 34.396 s | Source behavior span, not saved evaluation latency |
| Detection emission → response record | S6: 0.735 s | A record gap, not verified rule-enforcement latency |
| Indexed delay field | S6 cohort p50 833.24 ms, p95 1,680.43 ms | Mixed event-time bases; not universal end-to-end delay |
| Last present → first absent checkpoint | S6: 112.798 s | Bounds observed disappearance; does not prove TTL overrun |

Use source-event time for behavior ordering, Manager receipt time for arrival review, and ingestion time for index arrival. The Sysmon event's source time and Windows Event Log system time are also distinct. Preserve UTC in exports while allowing Kibana to display UTC+07:00.


![Recorded S6 containment checkpoints](../screenshots/11-evaluation/A13-EVAL-04__s6-detection-response-and-recovery-bounds__316.png)

**Figure 316. Recorded S6 containment checkpoints.**

The planned expiry falls just after the last table-present sample, while the first absent/recovered sample occurs later. The evidence verifies sampled states but cannot locate the exact removal instant between them. This prevents a sampling gap from being reported as a measured TTL failure.

## S5 Coverage Has Several Layers

The selected nine request IDs each have app and Nginx observations: one upload and eight beacons. This is 9/9 paired coverage for those selected requests. Client audit records add Windows account/SID context. Sysmon process/network records are supplementary and require the command/request identity, ProcessGuid and destination to be checked before claiming an exact request match.

Redacted process command lines are not proof of all nine request identities. The runner does not use the client-generated labels as independent behavioral ground truth; the HTTP actor is verified at Nginx. A request ID remains a join key, not a trustworthy authentication token by itself.


![Scoped app/access-log pairing check for S5](../screenshots/11-evaluation/A13-EVAL-04__http-app-nginx-pair-coverage__318.png)

**Figure 318. Scoped app/access-log pairing check for S5.**

The query tests the selected request identifiers for missing or duplicate service-side observations. Its scope supports the described pairing, not the completeness of all Sysmon, Agent, or raw network events across the experiment.

## Other Limits

* The source and target are fixed lab assets. Results cannot estimate performance across a fleet or background workload.
* The run corpus is small and purposefully selected. Zero observed FP in a group does not establish a zero production FPR.
* All three detection approaches use explicit code, gates and policy. No trained classifier is part of the delivered system.
* The recovered source is the latest SOC snapshot. Historical run version strings do not prove byte-identical deployment throughout November.
* Finite watches, file polling, clock correction and timestamp precision affect ordering and latency. Later NTP synchronization does not retroactively correct earlier records.
* A FIM path/hash match confirms an integrity observation. Remote identity requires the companion authentication/impact join.
* PF enforcement is source-IP based. Both S5 users share containment; this is not user-specific isolation or EDR process blocking.
* Suricata is passive here. The offline reassembly check and the live firewall response answer different questions.

[Evaluation overview](README.md) · [Evidence boundaries](../docs/evidence-boundaries.md)
