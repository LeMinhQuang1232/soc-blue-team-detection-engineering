# Timing, Coverage, and Limits

## Distinct Time Measurements

The recorded timing values describe different stages of an experiment so each measurement must be interpreted according to its starting point, endpoint and the observations available.

| Measurement | Recorded example | Interpretation and limit |
|---|---|---|
| Phase start → target emission | S6: 347.792 s; S5: 40.859 s | Includes manually staged actions, polling and prerequisites so it does not measure function execution time |
| Source upload → last application beacon | S5: 34.396 s | Describes the span of source behavior rather than the latency saved by the evaluator |
| Detection emission → response record | S6: 0.735 s | Measures the gap between 2 records rather than verified firewall-enforcement latency |
| Indexed delay field | S6 review set: p50 833.24 ms; p95 1,680.43 ms | Combines different event-time bases and therefore does not represent a universal end-to-end delay |
| Last table-present sample → first table-absent checkpoint | S6: 112.798 s | Defines the observation interval within which the entry disappeared rather than proving a TTL overrun |

Use source-event time to order behavior, Manager receipt time to review event arrival and ingestion time to examine arrival in the index, since these timestamps describe different stages of processing. Sysmon's source time and the Windows Event Log system time must also remain distinct during comparison with UTC preserved in exports and UTC+07:00 used for the Kibana display.

<p align="center">
  <img src="../screenshots/11-evaluation/A13-EVAL-04__s6-detection-response-and-recovery-bounds__316.png" alt="Recorded S6 detection, response, and containment recovery checkpoints">
</p>

<p align="center"><strong>Figure 316. Recorded S6 containment checkpoints.</strong></p>

The planned expiry falls just after the last sample that found the address in the table while the first absent and recovered checkpoint occurs later. These observations confirm the states at the recorded checkpoints and bound the removal interval but they do not identify the exact removal time or establish that the sampling gap represents a TTL failure.

## S5 Coverage Across Evidence Sources

The selected coverage check includes nine request IDs, consisting of 1 upload and eight beacons with both application and Nginx observations available for each request. This gives paired coverage of `9/9` for the selected requests while client audit records provide the associated Windows account and SID context.

Sysmon process and network records provide supplementary endpoint context but linking them to an exact HTTP request requires checking the command or request identity, `ProcessGuid` and destination. Redacted process command lines cannot independently establish the identities of all 9 requests and the runner does not treat client-generated labels as independent behavioral ground truth.

HTTP actor identity is verified at Nginx while the request ID serves as a key for joining related observations rather than an authentication token that can be trusted on its own.

<p align="center">
  <img src="../screenshots/11-evaluation/A13-EVAL-04__http-app-nginx-pair-coverage__318.png" alt="S5 coverage check pairing application and Nginx records by request ID">
</p>

<p align="center"><strong>Figure 318. Scoped application and Nginx pairing check for S5.</strong></p>

The query checks the selected request IDs for missing or duplicate service-side observations supporting the reported pairing between application and Nginx records. Its scope remains limited to those requests and sources so the result does not establish complete capture of every Sysmon event, Agent record or raw network event across the experiment.

## Other Limits

- **Fixed lab assets:** The experiments use a fixed source and target so the results do not estimate performance across a larger fleet or under a representative background workload.

- **Selected run population:** The run collection is small and purposefully selected meaning that zero observed false positives within a group does not establish a zero false-positive rate in production.

- **Detection implementation:** All 3 detection approaches rely on explicit code, threshold conditions and policy rules with no trained classifier included in the delivered system.

- **Historical source identity:** The recovered source represents the latest SOC snapshot while version strings saved in historical runs do not establish that byte-identical code was deployed throughout November.

- **Timing and collection behavior:** Finite observation windows, file polling, clock corrections and timestamp precision affect event ordering and latency measurements while later NTP synchronization does not retroactively correct timestamps in earlier records.

- **FIM attribution:** A matching FIM path and hash confirms an integrity observation while establishing the remote identity responsible for that change requires the associated authentication and impact records to be joined.

- **Containment scope:** pfSense enforcement matches the source IP so both S5 users sharing that address are affected by the same block without providing user-specific isolation or EDR process blocking.

- **Sensor and enforcement roles:** Suricata operates as a passive sensor in this lab so the offline reassembly check evaluates detection under the tested packet arrangements while the live firewall response evaluates traffic containment.

[Evaluation overview](README.md) · [Evidence boundaries](../docs/evidence-boundaries.md)
