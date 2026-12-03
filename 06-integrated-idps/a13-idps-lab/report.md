# A13 Integrated IDPS — Technical Report

## 1. Purpose and Scope

I built A13 to connect detection engineering with a complete, reviewable response workflow for UIT's intrusion-detection and prevention coursework. The system collects endpoint, application and firewall observations, applies three detection approaches, correlates multistage behavior, and verifies temporary containment and recovery.

The evidence covers an owned four-VM lab. It retains normal controls, missed detections and a threshold retest. The selected results demonstrate specific lab behavior; they do not estimate performance for an enterprise fleet.

## 2. Architecture

VM1 is the pfSense gateway. VM2 is the Windows endpoint on `192.168.10.10`. VM3 is the Ubuntu DMZ on `192.168.20.10`. VM4 is the Ubuntu SOC on `192.168.30.10`. Their USER, DMZ and SOC networks terminate on separate pfSense interfaces. The administration host uses the SOC Host-Only network.

DMZ runs Nginx, the loopback Python web application, SSH, DNS, Suricata and a Wazuh Agent. SOC runs Wazuh Manager, the A13 runner and ELK. This separates monitored service execution from analysis. The observed endpoint is Windows Server 2022; the installation guide's Windows 11 option is not the OS shown in the final screenshots.

See the [Mermaid architecture](docs/architecture.md) for the network drawing and traffic planes. Suricata is a passive IDS. The prevention action is a pfSense rule/table change, not inline Suricata blocking.

## 3. Collection and Investigation

Agents send endpoint and DMZ logs to Manager. pfSense filterlog reaches SOC through rsyslog. The runner normalizes Manager archives and FIM alerts into a common event model while retaining raw references. Canonical SSH failures come from DMZ auth.log to avoid counting duplicated wrappers as independent authentication attempts.

Detection records pass through `custom.jsonl`, Wazuh rule 110101 and `alerts.json` to Logstash. Incidents, responses and verifications take the separate `scenario-direct.jsonl` route. Both routes reach Elasticsearch `a13-events-*` and Kibana. Therefore the original A13 index is not a copy of every Manager archive record.

A recorded DNS_POLICY example retains the same A13 event ID from emission to Manager alert and Kibana. Independent Windows FIM checks also compare native file hashes with the indexed alert. Those comparisons validate named records rather than assuming that a populated dashboard proves complete telemetry.

## 4. Detection and Correlation

A frozen baseline defines the run's window gates. Signature checks identify known patterns such as the HTTP marker and SSH failure burst. Anomaly checks combine port/deny behavior, DNS features and periodic beacon features. Specification checks compare behavior with allowed methods, zones and the independent record-ownership contract.

The runner emits signals and at most one incident per target type per run. S1 requires denied-port fan-out followed by a permitted service observation. S2_CHAIN additionally needs accepted lab authentication, impact and matching FIM. S3 requires a real non-owner record change. S6 requires reconnaissance before the credential/impact stage and then web abuse within 600 seconds.

This distinction matters: the S6 negative control retains S2 and S3 component incidents while remaining negative for the campaign. The selected positive records `marker_checked=false`; optional marker consistency must not be described as a mandatory condition of that run.

## 5. S5 Upload-to-Beacon Analysis

S5 uses two Windows local accounts on one source VM. The uploader maps to HTTP actor testerA and the beaconer to testerB. Both send requests to the DMZ, so this is same-host correlation rather than lateral movement between two endpoints.

The upload is an inert 33-byte literal named cv.pdf with declared type application/pdf. It starts with MZ and places the PDF marker at offset 25. These bytes model a mismatch; they do not form a valid executable or prove a parsed PDF. The service records HTTP 202, safe_fixture=true, stored=false and executed=false.

Nginx authenticates the actor and overwrites the backend identity header. A unique request ID joins each application/access-log pair. Pairing also checks actor, status, source, target and a one-second timestamp tolerance. At least eight testerB beacon pairs must follow the testerA upload within 60 seconds, with interval CV ≤ 0.25, size CV ≤ 0.15 and baseline URI frequency ≤ 0.01.


![S5 request pairing and beacon timing](screenshots/07-s5/A13-S5-04-S5-05__paired-requests-and-beacon-timing__203.png)

**Figure 203. S5 request pairing and beacon timing.**

The selected final test preserves one upload and eight paired beacons. The access-log calculation uses second-resolution timestamps; the incident detail uses the finer paired times. Both pass the interval gate, but their CV values are not interchangeable. This is scoped service-side coverage for the selected request IDs.

The final S5 test is TP and alert-only. A normal-fixture control and a same-actor control are validation TNs. They remain separate from the test denominator. Its saved 40.859-second latency starts at the manual ATTACK_START, after the upload, and must not be labeled upload-to-detection delay.

A separate S5 response run demonstrates that IP containment blocks both local users. Candidate source/path/fixture-hash values from another validation artifact remain review-only lab observations, not confirmed malware IOCs.

## 6. Evaluation and Tuning

The SOC backup supplies 18 selected runs across nine focus/purpose/baseline groups. B0 S1, S2 and S4 each contain one TP, one FN and one TN. S3 and S6 each have one TP and one TN. The selected S2_CHAIN test is FN. S5 has one positive test and two negative validation controls; the S4 B1 retest has one TP and no selected normal B1 run.

These groups have different targets and purposes, so I report their counts and metrics separately. Missing denominators are N/A. The small selected set and the lack of an independent normal B1 retest limit any claim about general false-positive behavior.

The S4 shorter-label variant reconstructed the synthetic payload while missing the original 44-character label gate. B1 lowered only that gate to 20. The retest reconstructed the same 2,048-byte payload with 164 fragments and produced TP.


![S4 threshold change and matched payload](screenshots/11-evaluation/A13-EVAL-03__threshold-diff-and-identical-payload__314.png)

**Figure 314. S4 threshold change and matched payload.**

The unchanged payload checksum supports a controlled before/after comparison. The new outcome demonstrates coverage of this known variant under B1. It does not replace the B0 FN or establish performance on unseen traffic.

S1's slow/lower-volume variant and S2's slow failures remain misses under B0. A later successful S2_CHAIN development run is documented separately from its selected test FN. This preserves what the experiments actually established.

## 7. Containment and Recovery

Response requires an authorized run profile, matching target, enabled response flag, valid frozen baseline and a bounded TTL. The runner restricts its PF command to the fixed Windows source. A forced SSH command calls the firewall helper, which manages the table, response metadata, state removal and expiry reconciliation.

Verification separates intent, table membership, PF enforcement and fresh client behavior. A table-present record alone cannot prove blocking; PF counters and new service requests are required. Recovery must test a service that the restored policy permits.


![S6 detection, response and sampled recovery bounds](screenshots/11-evaluation/A13-EVAL-04__s6-detection-response-and-recovery-bounds__316.png)

**Figure 316. S6 detection, response and sampled recovery bounds.**

The 347.792-second saved latency covers the staged campaign. The 0.735-second gap to a response record is not an enforcement benchmark. Last-present and first-absent samples leave a 112.798-second observation interval, so the record does not prove a TTL overrun.

The historical block-window review found five Windows and seventeen DMZ archive records and a DMZ-local health 200. This supports observed telemetry delivery and local availability during containment, without proving continuous Active status at every instant.

## 8. Supplementary Checks and Limits

A standalone Sysmon whoami process was matched between Windows and Manager by ProcessGuid, Event ID and Windows Record ID. It was absent from the original A13 index, then imported into a separate review index with preserved event time, source hash and December 3 import metadata. The copy supports later inspection rather than retrospective real-time-indexing claims.

The native Wazuh GUI review confirms two A13 Agents Active and available custom rules on December 3. Its native indexer does not contain the full November scenario history. Kibana remains the core historical interface; a current Agent summary cannot prove scenario execution.

Offline Suricata replay detected the same marker in control, segmented and fragmented PCAPs. The checks used disabled checksum validation and are not live IPS or universal anti-evasion results. The recovered 24-test runner suite passes, but fixtures do not replace end-to-end deployment validation.

The runner is finite and file-polled, with fixed lab identities and contracts. Source/receipt/index time, corrected clocks, timestamp precision and collection gaps constrain latency and attribution. These limits are part of the findings and guide the next iteration: broader normal controls, independent variants, persistent state and stronger required-field validation.

## 9. Evidence and Supporting Sources

The report is derived from the supplied project description, installation and execution guides, classified screenshots and selected SOC backup. The GitHub project links the scenario analyses, grouped metrics, image provenance and source inventory for each finding.

Technical interpretation is supported by the [Wazuh integration guide](https://documentation.wazuh.com/current/integrations-guide/elastic-stack/index.html), [Microsoft Sysmon documentation](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events), [Netgate firewall troubleshooting](https://docs.netgate.com/pfsense/en/latest/troubleshooting/firewall.html), [Suricata 7 options](https://docs.suricata.io/en/suricata-7.0.17/command-line-options.html) and [OWASP file-upload guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html). These explain mechanisms; the lab results come from the supplied evidence.

[Back to the project overview](README.md).
