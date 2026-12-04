# Offline Reassembly Check

This optional check evaluates whether Suricata can detect the same harmless HTTP marker when the request is split across TCP segments or carried in fragmented IPv4 packets. The tests run on the DMZ VM using generated PCAP files as offline input without transmitting packets onto a live network interface.

## Test Inputs and Results

Scapy 2.5.0 was used to generate 3 cases, each containing a TCP handshake, the same HTTP request and connection-closing packets. The manifest records the request hash, TCP split offset, fragment size and individual PCAP hashes so that the inputs can be identified and compared.

Each case was processed in a separate output directory using the copied Suricata configuration and rule set with the following results:

| Case | Packet count | Suricata exit | SID 1000001 alerts |
| :--- | ---: | ---: | ---: |
| Control | 6 | 0 | 1 |
| TCP segmented | 7 | 0 | 1 |
| IPv4 fragmented | 9 | 0 | 1 |

<p align="center">
  <img src="../screenshots/12-optional/A13-OPT-03__synthetic-pcap-generation-and-hashes__343.png" alt="Generated PCAP cases and manifest">
</p>

<p align="center">
  <strong>Figure 343. Generated PCAP cases and manifest.</strong>
</p>

The manifest identifies the 3 synthetic inputs and their hashes while the unchanged HTTP request allows the comparison to focus on differences in packet representation. The raw PCAP files are retained outside this public package.

<p align="center">
  <img src="../screenshots/12-optional/A13-OPT-03__segmented-and-fragmented-alert-results__345.png" alt="Segmented and fragmented replay results">
</p>

<p align="center">
  <strong>Figure 345. Segmented and fragmented replay results.</strong>
</p>

Both the TCP-segmented and IPv4-fragmented cases completed successfully and produced the same marker alert as the control. These results support detection after reassembly for the specific inputs and configuration tested without establishing resistance to all overlapping segments, malformed fragments, endpoint/sensor interpretation differences or other evasion techniques.

## Interpretation and Limitations

The replay used `-k none` to disable checksum validation for the generated fixtures which limits how closely the check represents real network traffic. The results therefore do not validate network checksum handling and Suricata operated as a passive IDS rather than an inline prevention system.

SID 1000001 matches the lab URI `/a13-signature-check` and serves as a harmless detection marker rather than an exploit signature. Successful detection was verified by querying for that SID because a zero Suricata exit code alone only confirms that processing completed successfully.

These optional replay cases are reported separately and are not included in the denominator of the confusion matrix for the 18 scenario runs.

[Suricata command-line options](https://docs.suricata.io/en/suricata-7.0.17/command-line-options.html) · [Evidence index](../screenshots/evidence-index.md)

[← Back to the project overview](../README.md)
