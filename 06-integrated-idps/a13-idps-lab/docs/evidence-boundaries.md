# Evidence Boundaries and Later Reviews

The evidence set combines several kinds of observations. They should be interpreted in their recorded scope rather than assembled into a single uninterrupted demonstration.

| Evidence kind | What it supports | What it does not establish |
|---|---|---|
| Historical run artifacts and screenshots | Behavior, saved target outcome, references and run policy | A larger independent test population |
| Configuration review | Contents and current state when reviewed | Exact contents at every earlier run |
| Native Wazuh GUI review, December 3 | Manager access, two current A13 Agents Active, rule inventory | Scenario alerts indexed there in November |
| Historical archive copy | Searchable rendering of the matched original record | Original real-time ingestion into that review index |
| Offline PCAP replay | Marker detection after the tested reassembly cases | Live inline IPS or all evasion resistance |
| Host/SOC backup hash match | Integrity of the copied SOC archive | Confirmed backup of every DMZ/Windows file |

## Native Wazuh GUI

The December 3 review shows `A13_DMZ` (002) and `A13_WIN` (003) Active in both CLI and GUI. Legacy `WIN-ENDPOINT` (001) remains disconnected and is outside the two-node A13 endpoint scope. It must not be deleted or relabeled merely to make the global percentage equal 100%.


![December 3 Wazuh Manager status and Agent summary](../screenshots/13-wazuh-gui/A13-WUI-01__current-manager-status-and-agent-summary__356.webp)

**Figure 356. December 3 Wazuh Manager status and Agent summary.**

The two A13 Agents are Active at review time. This is useful enrollment and management-plane evidence. It does not prove the individual S1–S6 experiments or continuous November connectivity.

The native indexer inventory shown in the review ends on November 8; the overview's last-24-hours alert count is zero. Earlier archived November 25 alerts still exist on Manager. Thus an empty native dashboard is not evidence that the historical scenarios never ran. The core A13 results were investigated through Elasticsearch/Kibana.

Custom rule definitions (`110100` setup, `110101` detection, `110102` incident, `110103` response) are visible. A rule's existence is configuration evidence. The published pipeline routes incidents/responses/verifications directly to ELK; it does not require those records to pass every named Wazuh rule.

## Standalone Windows FIM and Sysmon

The Windows FIM review matches `c:\a13_lab\fim\ready.txt` against rule 550 and the native file SHA-256:

`a5100610f433d01746d6b8c404f4295c2e89f73fb849f4e6bdca0a715482a476`


![Expanded Windows FIM record](../screenshots/12-optional/A13-OPT-04__windows-fim-detail-b__333.png)

**Figure 333. Expanded Windows FIM record.**

The alert and independent file-hash check support this recorded integrity change. It is standalone endpoint evidence, not a substitute for the DMZ impact/FIM path in the S6 credential stage.

A separate `whoami.exe` creation was found in Windows Sysmon and the Manager archive:

* Event ID **1**; Windows Record ID **11196**.
* Process GUID **`{357fe0f8-f7f1-6b06-5f01-000000002e00}`**.
* Sysmon time **2026-11-25T15:00:01.794Z**.
* Parent `powershell.exe`; Agent 003.

The Manager ID `1795618803.1012989` appears on both process creation and termination records in the reviewed archive. Match the GUID **plus Event ID and Windows Record ID**; do not assume that Manager ID alone uniquely identifies the desired event.

The creation record was absent from the original A13 indexes. A copy was imported into **`a13-hids-review-20261130`** at **2026-12-03T03:26:17.065383Z**, keeping event time and `imported_at` separately and labeling `historical_archive_copy`.


![Review copy preserving original identity, source and hash](../screenshots/12-optional/A13-OPT-04__sysmon-review-source-hash-and-record-id__342.png)

**Figure 342. Review copy preserving original identity, source and hash.**

The separate review index retains the source archive path, record identity and SHA-256 3f8e528c5c72e1eb9b419d39c7e0cf1a255239d17211f6d0c8d668e87925b1ea. The read-back matched the exported source record. This makes later inspection traceable while preserving the fact that the original event was not found in the initial A13 index.

The index name's `20261130` suffix is a review label, not the upload date or proof of November 30 ingestion. A checksum confirms byte correspondence for the stated hash basis; it is not an external authenticity attestation.

## Source Availability

The SOC backup contains the recovered runner and tests. Other executable/configuration files are reconstructed from the supplied installation guide and documented patches. Each is marked in [source provenance](../src/source-provenance.json). A shared version string does not establish that the latest recovered source hash was used in every prior run.

The full SOC backup matched SHA-256 after transfer to the administration host. Raw DMZ and Windows transfers were not independently confirmed in this evidence set. Neither private archives nor raw credential-bearing Sysmon command lines are published.

[Back to the project overview](../README.md).
