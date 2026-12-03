# Offline Reassembly Check

The optional section tests whether the same harmless HTTP marker is still detected after TCP segmentation or IPv4 fragmentation. It runs Suricata against generated PCAP files on DMZ; it does not transmit the packets onto a live interface.

Scapy 2.5.0 generated three cases with a handshake, the same HTTP request, and connection ending packets. The manifest records the request hash, TCP split offset, fragment size and individual file hashes. Each run uses its own output directory and the copied configuration/rule set.

| Case | Packet count | Suricata exit | SID 1000001 alerts |
|---|---:|---:|---:|
| Control | 6 | 0 | 1 |
| TCP segmented | 7 | 0 | 1 |
| IPv4 fragmented | 9 | 0 | 1 |


![Generated PCAP cases and manifest](../screenshots/12-optional/A13-OPT-03__synthetic-pcap-generation-and-hashes__343.png)

**Figure 343. Generated PCAP cases and manifest.**

The manifest identifies the three synthetic inputs and their hashes. Keeping the HTTP request constant controls the payload while changing its packet representation. Raw PCAP files remain outside this public package.


![Segmented and fragmented replay results](../screenshots/12-optional/A13-OPT-03__segmented-and-fragmented-alert-results__345.png)

**Figure 345. Segmented and fragmented replay results.**

Both cases finish successfully and emit the same marker SID. This supports detection after reassembly for these specific inputs under the tested configuration. It does not establish resistance to all overlaps, malformed fragments, endpoint/sensor differentials, or evasions.

Replay used `-k none`, disabling checksum validation. This accommodates the generated fixture but limits fidelity; the result must not be described as validation of real network checksums. Suricata was a passive IDS here, not inline prevention. These cases are not added to the 18 scenario-run confusion-matrix denominator.

The marker rule matches the lab HTTP URI `/a13-signature-check`; it is not an exploit signature. A zero exit code alone is insufficient: the SID query is what verifies that the intended alert occurred.

[Suricata command-line options](https://docs.suricata.io/en/suricata-7.0.17/command-line-options.html) · [Evidence index](../screenshots/evidence-index.md)

[Back to the project overview](../README.md).
