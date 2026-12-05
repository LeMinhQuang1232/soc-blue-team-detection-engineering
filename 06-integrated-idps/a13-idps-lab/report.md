# A13 Integrated IDPS — Technical Report

## 1. Purpose and Scope

I built A13 to connect detection engineering with a complete, reviewable response workflow for UIT's intrusion-detection and prevention coursework. The system collects endpoint, application and firewall observations, applies 3 detection approaches, correlates multistage behavior and verifies temporary containment and recovery.

The experiments were conducted in an owned four-VM lab and retain normal controls, missed detections and a threshold retest, so the selected findings describe specific lab behavior rather than estimated performance across an enterprise fleet.

## 2. Architecture

VM1 runs pfSense as the gateway, while VM2 is the Windows endpoint at `192.168.10.10`, VM3 hosts the Ubuntu DMZ at `192.168.20.10` and VM4 hosts the Ubuntu SOC at `192.168.30.10`. Their USER, DMZ and SOC networks connect to separate pfSense interfaces, while the administration host accesses SOC through the Host-Only network.

The DMZ hosts Nginx, the loopback-bound Python web application, SSH, DNS, Suricata and a Wazuh Agent, while SOC runs Wazuh Manager, the A13 runner and ELK, keeping monitored service execution separate from analysis. The recorded Windows endpoint runs Windows Server 2022 rather than the Windows 11 guest option described in the installation guide.

The [architecture and traffic flow](docs/architecture.md) page explains the network layout and traffic paths with Suricata operating as a passive IDS and pfSense providing enforcement through firewall rule and table changes.

## 3. Collection and Investigation

Windows and DMZ Agents forward their logs to Wazuh Manager, while pfSense filterlog reaches SOC through rsyslog. The runner normalizes Manager archives and FIM alerts into a common event model while retaining raw source references using DMZ `auth.log` as the canonical source of SSH failures so that duplicated wrappers are not counted as independent authentication attempts.

Detection records pass through `custom.jsonl`, Wazuh rule `110101` and `alerts.json` before reaching Logstash, while incidents, responses and verifications follow the separate `scenario-direct.jsonl` route. Both routes feed Elasticsearch `a13-events-*` and Kibana without making the original A13 indexes a complete copy of every Manager archive record.

A recorded `DNS_POLICY` example retains the same A13 event ID across runner emission, the Manager alert and Kibana, while independent Windows FIM checks compare native file hashes with the indexed alert. These comparisons validate the matched records without assuming that a populated dashboard establishes complete telemetry collection.

## 4. Detection and Correlation

A frozen baseline fixes the window thresholds used by each run, while signature checks identify known patterns such as the HTTP marker and Wazuh authentication patterns. Anomaly checks assess port and deny behavior, SSH failure counts, DNS features and periodic beacon features, while specification checks compare observed behavior with permitted methods, DNS zones and the independent record-ownership contract.

The runner emits signals and at most one incident per target type in each run with S1 requiring denied-port fan-out followed by permitted service activity and `S2_CHAIN` additionally requiring accepted lab authentication, file impact and matching FIM evidence. S3 requires an actual non-owner record modification, while S6 requires reconnaissance followed by the credential and impact stage then web abuse within 600 seconds.

The S6 negative control illustrates this distinction by retaining S2 and S3 component incidents without satisfying the complete campaign target. The selected positive run also records `marker_checked=false` so optional campaign-marker consistency must not be presented as a mandatory condition of that result.

## 5. S5 Upload-to-Beacon Analysis

S5 uses 2 Windows local accounts on one source VM with the uploader operating as HTTP actor `testerA` and the beaconer as `testerB`. Both send requests to the DMZ making this a same-host correlation experiment rather than lateral movement between 2 endpoints.

The upload fixture is an inert **33-byte literal** named `cv.pdf` with the declared content type `application/pdf`, beginning with `MZ` and placing the PDF marker at byte offset 25. These bytes model a signature mismatch without forming a valid executable or establishing a successfully parsed PDF and the service returns HTTP `202` while recording `safe_fixture=true`, `stored=false` and `executed=false`.

Nginx authenticates the HTTP actor and overwrites the backend identity header, while a unique request ID connects each application/access-log pair. Pairing also checks actor, status, source, target and a one-second timestamp tolerance after which at least 8 `testerB` beacon pairs must follow the `testerA` upload within 60 seconds with interval CV ≤ `0.25`, response-size CV ≤ `0.15` and baseline URI frequency ≤ `0.01`.

<p align="center">
  <img src="screenshots/07-s5/A13-S5-04-S5-05__paired-requests-and-beacon-timing__203.png" alt="S5 application and access-log pairing with upload-to-beacon timing">
</p>

<p align="center"><strong>Figure 203. S5 request pairing and beacon timing.</strong></p>

The selected final test preserves 1 upload and 8 paired beacons, providing service-side coverage for those request IDs. The access-log calculation uses second-resolution timestamps, while the incident detail uses finer paired times so both can satisfy the interval condition without their CV values being interchangeable.

The final S5 test is TP and alert-only, while the normal-fixture and same-actor controls are validation TNs that remain outside its test denominator. Its saved **40.859-second** latency starts at the manual `ATTACK_START` after the upload and must therefore not be described as upload-to-detection delay.

A separate response run demonstrates that source-IP containment affects both local users because they share one address. Candidate source-IP, path and fixture-hash values from another validation artifact remain review-only lab observations rather than confirmed malware IOCs.

## 6. Evaluation and Tuning

The evaluation uses **18 selected runs** from the SOC backup across **9 groups defined by focus, purpose and baseline**. Under B0, S1, S2 and S4 each contain 1 TP, 1 FN and 1 TN, while S3 and S6 each contain 1 TP and 1 TN.

The selected `S2_CHAIN` test is FN, while S5 contains 1 positive test and 2 negative validation controls. The S4 retest under B1 contributes 1 TP without a selected normal B1 run so these outcomes remain separated according to their targets, purposes and baselines.

I report the counts and metrics by group with metrics whose denominators are zero shown as `N/A`. The small selected set and the absence of an independent normal B1 retest limit any conclusion about general false-positive behavior.

The shorter-label S4 variant reconstructed the synthetic payload but failed B0's 44-character label threshold, prompting a controlled change that lowered only this threshold to 20 in B1. The retest reconstructed the same **2,048-byte payload** from **164 fragments** and produced TP.

<p align="center">
  <img src="screenshots/11-evaluation/A13-EVAL-03__threshold-diff-and-identical-payload__314.png" alt="S4 threshold comparison with the same reconstructed payload before and after tuning">
</p>

<p align="center"><strong>Figure 314. S4 threshold change and matched payload.</strong></p>

The unchanged payload checksum supports the before-and-after comparison with the new outcome demonstrating detection of this known variant under B1. The original B0 FN remains unchanged and the retest does not establish performance on unseen traffic.

S1's slower, lower-volume variant and S2's slow authentication sequence remain misses under B0, while the later successful `S2_CHAIN` development run is documented separately from its selected test FN so that the evaluation preserves what each experiment established.

## 7. Containment and Recovery

Response requires an authorized run profile, a matching target, an enabled response flag, a valid frozen baseline, a bounded TTL with the runner restricting PF operations to the fixed Windows source. A forced SSH command invokes the firewall helper, which manages table entries, response metadata, state removal and expiry reconciliation.

Verification distinguishes the intended action, table membership, firewall enforcement and fresh client behavior, since a table-present record alone does not establish that traffic was blocked. Matching PF counter observations and new service requests are required to assess the network effect, while recovery must be checked against a service permitted by the restored policy.

<p align="center">
  <img src="screenshots/11-evaluation/A13-EVAL-04__s6-detection-response-and-recovery-bounds__316.png" alt="S6 detection and response timestamps with sampled containment recovery bounds">
</p>

<p align="center"><strong>Figure 316. S6 detection, response and sampled recovery bounds.</strong></p>

The saved **347.792-second** latency covers the staged campaign, while the **0.735-second** gap between detection emission and the response record does not measure firewall-enforcement latency. The last table-present and first table-absent samples leave a **112.798-second** observation interval, preventing the exact removal time from being identified or a TTL overrun from being established.

The historical block-window review found 5 Windows records and 17 DMZ records in the Manager archives and also identified a DMZ-local health request returning HTTP `200`. These observations support telemetry delivery and local service availability at the recorded times without establishing continuous Agent Active status throughout containment.

## 8. Supplementary Checks and Limits

A standalone Sysmon `whoami` process event was matched between Windows and Manager using `ProcessGuid`, Event ID and Windows Record ID. Because it was absent from the original A13 index, a copy was imported into a separate review index with its event time, source hash and December 3 import metadata preserved, supporting later inspection without presenting the copy as evidence of original real-time indexing.

The native Wazuh GUI review shows 2 A13 Agents as Active and the custom rules available on December 3, while its native indexer does not contain the full November scenario history. Kibana remains the core historical investigation interface and the current Agent summary documents management status rather than proving that the scenarios were executed.

Offline Suricata replay detected the same marker in the control, segmented and fragmented PCAPs with checksum validation disabled for those checks. These results concern the tested offline cases rather than live IPS enforcement or universal resistance to evasion just as the recovered runner's 24 passing fixture-based tests do not replace end-to-end deployment validation.

The runner uses finite observation periods and file polling with fixed lab identities and contracts, while differences between source, receipt and index time, together with clock corrections, timestamp precision and collection gaps, constrain latency and attribution. These findings guide the next iteration toward broader normal controls, independent attack variants, persistent state and stronger validation of required fields.

## 9. Evidence and Supporting Sources

This report draws on the project description, installation and execution guides, classified screenshots and selected SOC backup with the repository connecting each finding to its scenario analysis, grouped metrics, image provenance and source inventory.

Technical interpretation is supported by the [Wazuh integration guide](https://documentation.wazuh.com/current/integrations-guide/elastic-stack/index.html), [Microsoft Sysmon documentation](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events), [Netgate firewall troubleshooting](https://docs.netgate.com/pfsense/en/latest/troubleshooting/firewall.html), [Suricata 7 options](https://docs.suricata.io/en/suricata-7.0.17/command-line-options.html), and [OWASP file-upload guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) while the experimental results come from the project's recorded evidence.

[Back to the project overview](README.md).
