# Evidence Boundaries and Later Reviews

The evidence collection includes historical run records, configuration checks and later reviews carried out at different times. These materials document different aspects of the lab so their conclusions depend on the scope and timing of each observation rather than forming one uninterrupted demonstration.

| Evidence type | What it supports | What it does not establish |
|---|---|---|
| Historical run artifacts and screenshots | Recorded behavior, saved target outcomes, evidence references and run policy | Results from a larger independent test population |
| Configuration review | Configuration contents and system state at the time of review | The exact configuration used during every earlier run |
| Native Wazuh GUI review on December 3 | Manager access, 2 Active A13 Agents and the custom rule inventory | The presence of November scenario alerts in the native indexer |
| Historical archive copy | A searchable copy matched to its original archive record | Real-time ingestion into the review index when the event occurred |
| Offline PCAP replay | Marker detection in the tested reassembly cases | Live inline prevention or resistance to every evasion technique |
| Matching SOC and host backup hashes | Transfer integrity of the copied SOC archive | A verified backup of every DMZ and Windows file |

## Native Wazuh GUI

The December 3, 2026 review shows `A13_DMZ` (002) and `A13_WIN` (003) as Active in both the CLI and GUI. The legacy `WIN-ENDPOINT` registration (001) remains disconnected and falls outside the two-endpoint A13 scope which explains why the overall Agent coverage can remain below 100% even when both A13 Agents are connected. That legacy entry should retain its original identity and status rather than being removed or renamed solely to change the displayed percentage.

<p align="center">
  <img src="../screenshots/13-wazuh-gui/A13-WUI-01__current-manager-status-and-agent-summary__356.webp" alt="Wazuh Manager status and Agent summary on December 3">
</p>

<p align="center"><strong>Figure 356. Wazuh Manager status and Agent summary on December 3.</strong></p>

Together with the CLI check, the Manager summary confirms that both A13 Agents were connected at the time of review and available through the management interface. The individual S1–S6 results and their historical connectivity must still be assessed from the corresponding run artifacts, since this later status check does not establish continuous connectivity throughout November.

The native indexer inventory shown during the review contains alert indexes dated only up to November 8 while the overview reports no alerts within its last-24-hours window. November 25 alerts are still present in the Manager archives so the empty native dashboard does not indicate that the historical scenarios were never executed. The core A13 results were investigated through Elasticsearch and Kibana.

The GUI also displays the custom rules for setup (`110100`), detection (`110101`), incident (`110102`) and response (`110103`) records, confirming that those definitions are present in the reviewed configuration. However, in the published pipeline, incident response and verification records are sent directly to ELK and do not depend on passing through each of these Wazuh rules.

## Standalone Windows FIM and Sysmon

The Windows FIM review associates `c:\a13_lab\fim\ready.txt` with rule `550` and matches the recorded file hash against an independent SHA-256 check:

```text
a5100610f433d01746d6b8c404f4295c2e89f73fb849f4e6bdca0a715482a476
```

<p align="center">
  <img src="../screenshots/12-optional/A13-OPT-04__windows-fim-detail-b__333.png" alt="Expanded Windows FIM record for ready.txt">
</p>

<p align="center"><strong>Figure 333. Expanded Windows FIM record.</strong></p>

The FIM alert and independent file-hash check support the recorded integrity change on the Windows endpoint. This is a standalone observation while the S6 credential stage requires its own evidence of file impact and the matching FIM path on DMZ.

A separate process-creation event for `whoami.exe` was found in Windows Sysmon and the Manager archive with the following identifying fields:

| Field | Recorded value |
|---|---|
| Sysmon Event ID | `1` |
| Windows Record ID | `11196` |
| Process GUID | `{357fe0f8-f7f1-6b06-5f01-000000002e00}` |
| Sysmon event time | `2026-11-25T15:00:01.794Z` |
| Parent process | `powershell.exe` |
| Wazuh Agent ID | `003` |

The Manager ID `1795618803.1012989` appears on both process-creation and process-termination records in the reviewed archive so the creation event must be identified using the Process GUID together with the Sysmon Event ID and Windows Record ID. The Manager ID alone is insufficient to distinguish the intended event.

The creation record was not found in the original A13 indexes so a copy was imported into `a13-hids-review-20261130` at `2026-12-03T03:26:17.065383Z`. The review document keeps the original event timestamp separate from `imported_at` and identifies the import as `historical_archive_copy` preserving the distinction between when the event occurred and when it became available in the review index.

<p align="center">
  <img src="../screenshots/12-optional/A13-OPT-04__sysmon-review-source-hash-and-record-id__342.png" alt="Sysmon review copy retaining source archive details, record identity, and hash">
</p>

<p align="center"><strong>Figure 342. Sysmon review copy retaining source details, record identity and hash.</strong></p>

The review copy retains the source archive path, record identity and source-record SHA-256 value `3f8e528c5c72e1eb9b419d39c7e0cf1a255239d17211f6d0c8d668e87925b1ea`. Reading the document back from the index produced a match with the exported source record, allowing later inspection to be traced to that record without presenting the import as part of the original ingestion.

The `20261130` suffix is a review label rather than the upload date or evidence of ingestion on November 30. Likewise, the checksum confirms byte correspondence under the documented hash basis but does not provide an external attestation of the record's authenticity.

## Source Availability

The SOC backup contains the recovered runner and test files while the other executable and configuration files were reconstructed from the supplied installation guide and documented patches. The [source provenance inventory](../src/source-provenance.json) identifies these origins so that recovered files can be distinguished from reconstructed references. A shared version string does not establish that every earlier run used the exact source hash of the latest recovered runner.

Transfer integrity was verified for the full SOC backup by matching its SHA-256 value after copying it to the administration host. Equivalent checks for raw DMZ and Windows transfers were not independently confirmed in this evidence set so the verified backup scope remains limited to the SOC archive. Private archives and credential-bearing Sysmon command lines are excluded from the public repository.

[Back to the project overview](../README.md).
