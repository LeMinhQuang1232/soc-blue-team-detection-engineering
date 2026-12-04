# Network Security Projects

Lab projects connecting firewall policy, network segmentation, packet analysis, threat detection and infrastructure monitoring.

## Project Overview

### [Firewall, IDS, and Monitoring Lab](firewall-ids-monitoring-lab/)

This project establishes a segmented USER, DMZ and SOC_ADMIN environment. It combines pfSense firewall policy, Suricata intrusion detection and infrastructure monitoring to support incident analysis.

| Area | Implementation |
| :--- | :--- |
| Segmentation | Separate USER, DMZ and SOC_ADMIN networks with pfSense access policies |
| Detection | Suricata IDS alerts supporting network incident analysis |
| Monitoring | Prometheus metrics and Grafana dashboards for infrastructure visibility |
| Status | Completed |

### [Zeek-Suricata Network Threat Hunting and Reconnaissance Detection](network-threat-hunting-lab/)

This project reuses the segmented environment and adds repeatable PCAP investigations. Wireshark packet analysis, Zeek metadata and Suricata alerts support behavior aggregation, Python risk scoring and Wazuh integration.

| Area | Implementation |
| :--- | :--- |
| Collection | PCAP capture and Wireshark packet inspection |
| Investigation | Zeek metadata analysis and correlation with Suricata alerts |
| Detection | Behavior aggregation and Python risk scoring for reconnaissance detection |
| Integration | Wazuh integration for SIEM alerting |
| Status | Completed |

## How the Projects Connect

The firewall/IDS project provides the network topology, preventive policies and monitoring foundation. The threat-hunting project builds on that environment with packet investigation and behavioral analysis. Together, they connect network access control with evidence-based detection.

## Documentation Guide

Follow the documentation from network design to threat investigation:

1. **[Firewall, IDS, and monitoring overview](firewall-ids-monitoring-lab/README.md)** — Segmentation, firewall policy, Suricata detection and infrastructure monitoring.
2. **[Network threat-hunting overview](network-threat-hunting-lab/README.md)** — PCAP investigations, Zeek-Suricata correlation, risk scoring and Wazuh integration.

Refer to each project’s documentation for its configuration, investigation results and supporting evidence.

## Related Integrated Project

**[A13 — Integrated Intrusion Detection, Correlation and Automated Response](../06-integrated-idps/a13-idps-lab/)** extends the portfolio’s network monitoring, segmentation and firewall enforcement through a separate four-VM Wazuh + ELK lab.

A13 is **Project 08**. Its architecture, versions, run IDs, evidence are documented independently and its results remain separate from those of these projects.

[← Portfolio home](../README.md)
