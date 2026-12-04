# SOC Blue Team Detection Engineering Portfolio

## Overview

This repository is a portfolio of hands-on SOC Blue Team and Detection Engineering projects covering **telemetry collection, detection engineering, endpoint and network investigation, threat hunting, adversary emulation and incident response**.

Together, the projects follow a common workflow:

> **Collect telemetry → build detections → validate activity → investigate evidence → correlate across layers → contain → recover → tune → retest**

The portfolio is organized by **security function** while each project has its own architecture, documentation, evidence, validation results and troubleshooting notes.

> **Lab scope:** All emulation and response tests were performed in owned virtual machines using controlled lab data. Suricata operated as a passive IDS, containment was tested through the response mechanism documented in each project.

## Lab Architectures

The portfolio includes an initial Host-Only lab, a segmented pfSense environment and the four-VM A13 system. Each diagram below shows the architecture associated with its project group.

| Projects | Environment | Role in the portfolio |
|---|---|---|
| 1–3 | Host-Only network `192.168.56.0/24` with an Ubuntu/Wazuh server and a Windows endpoint | Telemetry onboarding, Wazuh detection engineering and LimaCharlie endpoint investigation |
| 4–7 | pfSense with USER `192.168.10.0/24`, DMZ `192.168.20.0/24` and SOC_ADMIN `192.168.30.0/24` | Network monitoring, threat hunting, controlled emulation and incident-response validation |
| 8 | 4 VMs separating the firewall, Windows endpoint, DMZ services and SOC analysis | Integrated Wazuh + ELK detection, incident correlation and temporary pfSense containment |

### Initial Host-Only Lab — Projects 1–3

Projects 1 and 2 establish telemetry collection and detection using Windows Security, Sysmon, Ubuntu SSH and Nginx logs. Project 3 adds LimaCharlie for endpoint investigation and isolation testing.

```mermaid
flowchart TB
    subgraph INITIAL["Host-Only Network: 192.168.56.0/24"]
        WIN_INITIAL["Windows Endpoint: 192.168.56.20"]
        SERVER_INITIAL["Ubuntu/Wazuh Server: 192.168.56.10"]

        WIN_INITIAL -->|"Windows Security and Sysmon via Wazuh Agent"| SERVER_INITIAL
        WIN_INITIAL -->|"Controlled HTTP and SSH requests"| SERVER_INITIAL
    end

    INTERNET_INITIAL["NAT / Internet"]
    LC_INITIAL["LimaCharlie EDR: Project 3"]

    WIN_INITIAL <--> INTERNET_INITIAL
    INTERNET_INITIAL <-->|"Endpoint telemetry and response commands"| LC_INITIAL
```

The Ubuntu server hosts Wazuh, Nginx and SSH. Host-Only networking carries communication between the 2 VMs while NAT provides Internet access for the cloud EDR connection.

### Segmented Lab — Projects 4–7

This environment separates USER, DMZ and SOC_ADMIN traffic through pfSense. The diagram combines the network controls, telemetry and investigation tools developed across Projects 4–7.

```mermaid
flowchart TB
    subgraph ENDPOINT["Windows Test Endpoint"]
        TESTS["Atomic Red Team, Native Commands and EICAR"]
        WIN["USER or SOC_ADMIN Test Role"]
        ENDLOG["Windows Security, Sysmon and Defender"]

        TESTS --> WIN
        WIN --> ENDLOG
    end

    PFS["pfSense: USER, DMZ and SOC_ADMIN"]

    subgraph DMZ["Ubuntu DMZ: 192.168.20.10"]
        SERVICES["Nginx and SSH"]
        IDS["Suricata IDS"]
        HUNT["PCAP → Zeek → Python Recon Analysis"]
        MONITOR["node_exporter, Prometheus and Grafana"]
        SIEM["Wazuh SIEM"]

        SERVICES -->|"Service logs"| SIEM
        IDS -->|"EVE JSON alerts"| SIEM
        HUNT -->|"Structured findings"| SIEM
    end

    WIN <-->|"Routed lab traffic"| PFS
    PFS <-->|"Permitted DMZ access"| SERVICES
    PFS -.->|"Traffic reaching the DMZ interface"| IDS
    ENDLOG -->|"Wazuh Agent telemetry via pfSense"| SIEM

    LC["LimaCharlie Cloud EDR"]
    ANALYST["SOC Investigation and Response"]

    WIN <-->|"Cloud telemetry and response commands"| LC
    SIEM --> ANALYST
    LC --> ANALYST
    MONITOR -->|"Infrastructure dashboards"| ANALYST
```

pfSense controls network access, Suricata provides passive IDS observations and Zeek/Python support capture-based investigation. Wazuh centralizes security alerts, LimaCharlie supports endpoint investigation, response and Prometheus/Grafana expose infrastructure health. Each project folder records its implementation and validation results.

### Integrated IDPS — Project 8

A13 separates DMZ service execution from SOC collection and analysis. Wazuh Manager, the Python detection/correlation runner and ELK operate on a dedicated SOC VM with pfSense providing temporary network containment.

```mermaid
flowchart TB
    subgraph A13["Four-VM A13 Environment"]
        PF_A13["VM1: pfSense Firewall"]
        WIN_A13["VM2: Windows Endpoint 192.168.10.10"]
        DMZ_A13["VM3: Ubuntu DMZ 192.168.20.10"]
        SOC_A13["VM4: Ubuntu SOC 192.168.30.10"]

        WIN_A13 <-->|"USER gateway: 192.168.10.1"| PF_A13
        DMZ_A13 <-->|"DMZ gateway: 192.168.20.1"| PF_A13
        SOC_A13 <-->|"SOC gateway: 192.168.30.1"| PF_A13
    end

    HOST_A13["Administration Host: 192.168.30.20"]
    HOST_A13 <-->|"Host-Only access: SSH and Kibana tunnel"| SOC_A13
```

The DMZ VM hosts the application and network sensors while the SOC VM analyzes telemetry, correlates incidents and triggers temporary containment through pfSense. A separate administration host connects to SOC over the Host-Only network and is not counted among the  lab VMs.

[View the detailed A13 architecture](06-integrated-idps/a13-idps-lab/docs/architecture.md).


## Project Progress

| Project | Focus | Documentation | Evidence |
|---|---|---|---|
| Wazuh Log Onboarding | Windows, Sysmon, Linux and Nginx telemetry collection | [README](01-siem/wazuh-log-onboarding/README.md) · [Report](01-siem/wazuh-log-onboarding/report.md) | [Evidence](01-siem/wazuh-log-onboarding/screenshots/evidence-index.md) |
| Wazuh Detection Engineering | Custom detections, validation and alert investigation | [README](01-siem/wazuh-detection-engineering/README.md) · [Report](01-siem/wazuh-detection-engineering/report.md) | [Evidence](01-siem/wazuh-detection-engineering/screenshots/evidence-index.md) |
| LimaCharlie EDR | Endpoint telemetry, detection, investigation and isolation | [README](02-edr-endpoint-security/limacharlie-edr-lab/README.md) · [Report](02-edr-endpoint-security/limacharlie-edr-lab/report.md) | [Evidence](02-edr-endpoint-security/limacharlie-edr-lab/screenshots/evidence-index.md) |
| Firewall, IDS and Monitoring | pfSense segmentation, Suricata IDS, Prometheus and Grafana | [README](03-network-security/firewall-ids-monitoring-lab/README.md) · [Report](03-network-security/firewall-ids-monitoring-lab/report.md) | [Evidence](03-network-security/firewall-ids-monitoring-lab/screenshots/evidence-index.md) |
| Network Threat Hunting | PCAP, Wireshark, Zeek, Suricata, Python scoring and Wazuh correlation | [README](03-network-security/network-threat-hunting-lab/README.md) · [Report](03-network-security/network-threat-hunting-lab/report.md) | [Evidence](03-network-security/network-threat-hunting-lab/screenshots/evidence-index.md) |
| Safe Adversary Emulation | Safe ATT&CK-aligned tests, cross-layer telemetry validation, cleanup and capability analysis | [README](04-adversary-emulation/safe-adversary-emulation-lab/README.md) · [Report](04-adversary-emulation/safe-adversary-emulation-lab/report.md) | [Evidence](04-adversary-emulation/safe-adversary-emulation-lab/screenshots/evidence-index.md) |
| SOC Detection Validation and Incident Response | Integrated incident execution, cross-layer triage, containment, recovery, gap analysis, tuning and retest | [README](05-incident-response/soc-detection-validation-and-incident-response/README.md) · [Report](05-incident-response/soc-detection-validation-and-incident-response/report.md) | [Evidence](05-incident-response/soc-detection-validation-and-incident-response/screenshots/evidence-index.md) |
| A13 Integrated IDPS | Wazuh + ELK, signature, anomaly and specification checks, scenario correlation and pfSense containment | [README](06-integrated-idps/a13-idps-lab/README.md) · [Report](06-integrated-idps/a13-idps-lab/report.md) | [Evidence](06-integrated-idps/a13-idps-lab/screenshots/evidence-index.md) |

## Key Outcomes

| Area | Outcome |
|---|---|
| Telemetry | Collected endpoint, authentication, web, firewall, IDS, EDR, network and host-metric telemetry |
| Detection Engineering | Built rule-based detections and lab-specific signature, anomaly and specification checks |
| Endpoint Security | Investigated process context with LimaCharlie, Sysmon and Wazuh, tested endpoint isolation |
| Network Security | Applied USER, DMZ and SOC_ADMIN segmentation with pfSense and least-privilege rules |
| Threat Hunting | Used PCAP, Wireshark, Zeek, Suricata and Python scoring for network investigation |
| Detection Validation | Compared expected and observed behavior, retained missed detections, documented gaps and retested tuned logic |
| Integrated IDPS | Connected Wazuh and ELK with Python run control, incident correlation and temporary pfSense containment |
| Incident Response | Documented containment and recovery results with incomplete checks identified in each project |
| Troubleshooting | Resolved or documented connectivity, event-channel, capture, parsing, timestamp and evidence-quality issues |

## Repository Structure

```text
soc-blue-team-detection-engineering/
├── README.md
├── 01-siem/
│   ├── wazuh-log-onboarding/
│   └── wazuh-detection-engineering/
├── 02-edr-endpoint-security/
│   └── limacharlie-edr-lab/
├── 03-network-security/
│   ├── firewall-ids-monitoring-lab/
│   └── network-threat-hunting-lab/
├── 04-adversary-emulation/
│   └── safe-adversary-emulation-lab/
├── 05-incident-response/
│   └── soc-detection-validation-and-incident-response/
└── 06-integrated-idps/
    └── a13-idps-lab/
```

## Skills Demonstrated

| Skill area | Practical evidence |
|---|---|
| SIEM and Log Onboarding | Agent deployment, data-source configuration and source-to-alert comparison |
| Detection Engineering | Wazuh rules/decoders, `wazuh-logtest`, window features, specification checks and tuning |
| Endpoint Investigation | Process context, Sysmon/Wazuh correlation and EDR isolation testing |
| Network Security | Firewall segmentation, least-privilege policy, IDS alerts and packet analysis |
| Threat Hunting | PCAP investigation, Zeek metadata and Python behavioral scoring |
| SIEM Integration | Logstash pipelines, Elasticsearch indexing and Kibana investigation |
| Adversary Emulation | Controlled ATT&CK-aligned tests with expected and observed telemetry |
| Incident Response | Triage, correlation, temporary containment, recovery and retest |
| Evaluation | Baseline-aware results, positive/negative controls, missed detections and evidence limitations |

## Project 1 — Wazuh Log Onboarding

The first project establishes the telemetry foundation by collecting **Windows Security, Sysmon, Ubuntu SSH and Nginx** events into Wazuh.

**Project links:** [README](01-siem/wazuh-log-onboarding/) · [Report](01-siem/wazuh-log-onboarding/report.md) · [Evidence](01-siem/wazuh-log-onboarding/evidence-log.md) · [Validation](01-siem/wazuh-log-onboarding/validation-tests.md)

## Project 2 — Wazuh Detection Engineering

The second project develops detections for **SSH brute force, repeated Windows logon failures, suspicious PowerShell and web attack patterns**, supported by rule validation and SOC-style investigation.

**Project links:** [README](01-siem/wazuh-detection-engineering/) · [Report](01-siem/wazuh-detection-engineering/report.md) · [Custom rules](01-siem/wazuh-detection-engineering/custom-rules.xml) · [Detections](01-siem/wazuh-detection-engineering/detections/)

## Project 3 — LimaCharlie EDR Detection and Response

This project focuses on **LimaCharlie process telemetry, Windows reconnaissance detection, Sysmon/Wazuh correlation and endpoint isolation testing**. The detailed report records the validation status and remaining evidence gaps.

**Project links:** [README](02-edr-endpoint-security/limacharlie-edr-lab/) · [Report](02-edr-endpoint-security/limacharlie-edr-lab/report.md) · [Detection rules](02-edr-endpoint-security/limacharlie-edr-lab/detection-rules.yml) · [Incident reports](02-edr-endpoint-security/limacharlie-edr-lab/incident-reports/)

## Project 4 — Firewall, IDS and Infrastructure Monitoring

This project combines **pfSense segmentation and least-privilege DMZ access** with Suricata IDS detection and Linux infrastructure monitoring through Prometheus and Grafana.

**Project links:** [README](03-network-security/firewall-ids-monitoring-lab/) · [Report](03-network-security/firewall-ids-monitoring-lab/report.md) · [Firewall](03-network-security/firewall-ids-monitoring-lab/firewall/) · [Suricata](03-network-security/firewall-ids-monitoring-lab/ids/suricata/) · [Monitoring](03-network-security/firewall-ids-monitoring-lab/monitoring/)

## Project 5 — Zeek-Suricata Network Threat Hunting

This project combines **PCAP, Wireshark, Zeek, Suricata, Python behavioral scoring and Wazuh correlation** to investigate network reconnaissance and tune a behavioral detector.

**Project links:** [README](03-network-security/network-threat-hunting-lab/) · [Report](03-network-security/network-threat-hunting-lab/report.md) · [PCAP investigations](03-network-security/network-threat-hunting-lab/pcap-investigations/) · [Python detector](03-network-security/network-threat-hunting-lab/python-detector/) · [Wazuh integration](03-network-security/network-threat-hunting-lab/wazuh-integration/)

## Project 6 — Safe Adversary Emulation and ATT&CK-Aligned Detection Testing

This project uses controlled tests for **PowerShell, discovery, authentication failures, HTTP transfer, reconnaissance and EICAR** comparing expected telemetry with recorded endpoint, network and SIEM evidence.

**Project links:** [README](04-adversary-emulation/safe-adversary-emulation-lab/) · [Report](04-adversary-emulation/safe-adversary-emulation-lab/report.md) · [Test catalog](04-adversary-emulation/safe-adversary-emulation-lab/test-catalog/test-index.md) · [Capability matrix](04-adversary-emulation/safe-adversary-emulation-lab/test-results/capability-matrix.md)

## Project 7 — SOC Detection Validation and Incident Response

This project validates an integrated incident involving **authentication failures, encoded PowerShell, discovery, network probing, HTTP transfer and a SQLi-like request**. It documents investigation, containment, recovery, tuning and retest including the remaining network-visibility limits.

**Project links:** [README](05-incident-response/soc-detection-validation-and-incident-response/) · [Report](05-incident-response/soc-detection-validation-and-incident-response/report.md) · [Incident report](05-incident-response/soc-detection-validation-and-incident-response/incident-report.md) · [Timeline](05-incident-response/soc-detection-validation-and-incident-response/attack-timeline.md) · [Detection coverage](05-incident-response/soc-detection-validation-and-incident-response/detection-coverage.md)

## Project 8 — A13 Integrated IDPS

A13 is a separate coursework project built around **Wazuh Manager, the ELK Stack, a Python detection runner and pfSense**. It separates the firewall, Windows endpoint, DMZ services and SOC analysis into 4 VMs. Its scenarios cover reconnaissance, SSH authentication, object-level authorization abuse, synthetic DNS traffic, a safe upload-to-beacon sequence and a multistage campaign.

The project demonstrates an integrated detection and response workflow from telemetry collection and incident correlation to temporary containment and recovery. The accompanying documentation covers the implementation, scenario validation and evaluation results with supporting evidence from across the lab.

**Project links:** [README](06-integrated-idps/a13-idps-lab/) · [Architecture](06-integrated-idps/a13-idps-lab/docs/architecture.md) · [Report](06-integrated-idps/a13-idps-lab/report.md) · [Scenarios](06-integrated-idps/a13-idps-lab/scenarios/README.md) · [Evaluation](06-integrated-idps/a13-idps-lab/evaluation/README.md) · [Evidence](06-integrated-idps/a13-idps-lab/screenshots/evidence-index.md)

## Integrated Lab Narrative

1. Collect endpoint, operating-system, application, authentication and network telemetry.
2. Build and validate detections using controlled activity.
3. Investigate and correlate endpoint, SIEM, EDR, firewall, IDS, PCAP and network metadata.
4. Compare expected vs observed telemetry and identify detection gaps.
5. Contain and recover the affected endpoint where required.
6. Tune detections and retest the workflow.

## Reference Documentation

These resources provide technical background for the portfolio. Each project records the versions, configuration and behavior actually tested. Related use cases describe alternative approaches and do not establish implementation or validation in this repository.

### SIEM and Detection Engineering

- [Wazuh Documentation](https://documentation.wazuh.com/current/)
- [Wazuh Architecture](https://documentation.wazuh.com/current/getting-started/architecture.html)
- [Wazuh Rules](https://documentation.wazuh.com/current/user-manual/ruleset/rules/index.html)
- [Wazuh Decoders](https://documentation.wazuh.com/current/user-manual/ruleset/decoders/index.html)
- [Testing Wazuh Rules and Decoders](https://documentation.wazuh.com/current/user-manual/ruleset/testing.html)

### Endpoint Security and EDR

- [Microsoft Sysmon](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon)
- [Sysmon Events](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events)
- [LimaCharlie Documentation](https://docs.limacharlie.io/)
- [LimaCharlie Response Actions](https://docs.limacharlie.io/8-reference/response-actions/)
- [Wazuh File Integrity Monitoring](https://documentation.wazuh.com/current/proof-of-concept-guide/poc-file-integrity-monitoring.html)

### Network Security

- [pfSense Documentation](https://docs.netgate.com/pfsense/en/latest/)
- [Suricata Documentation](https://docs.suricata.io/)
- [Integrating Suricata Network IDS with Wazuh](https://documentation.wazuh.com/current/proof-of-concept-guide/integrate-network-ids-suricata.html)
- [Zeek Documentation](https://docs.zeek.org/en/current/)
- [Wireshark Documentation](https://www.wireshark.org/docs/)
- [tcpdump Manual](https://www.tcpdump.org/manpages/tcpdump.1.html)

### ELK Integration

- [Wazuh and Elastic Stack Integration](https://documentation.wazuh.com/current/integrations-guide/elastic-stack/index.html)
- [Logstash Multiple Pipelines](https://www.elastic.co/docs/reference/logstash/multiple-pipelines)

### Monitoring and Adversary Emulation

- [Prometheus Documentation](https://prometheus.io/docs/)
- [PromQL Basics](https://prometheus.io/docs/prometheus/latest/querying/basics/)
- [Grafana Documentation](https://grafana.com/docs/grafana/latest/)
- [MITRE ATT&CK](https://attack.mitre.org/)
- [Atomic Red Team Documentation](https://www.atomicredteam.io/docs/atomic-red-team)

### Related Detection Use Cases and Background

- [Detecting DNS Tunneling Attacks with Wazuh](https://wazuh.com/blog/detecting-dns-tunneling-attacks-with-wazuh/) — background on DNS indicators and an alternative Wazuh detection approach.
- [OWASP API1:2023 — Broken Object Level Authorization](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/) — background for object-ownership checks.
- [Wazuh: Detecting Web Attacks — Community Lab Guide (PDF)](https://netwerklabs.com/wp-content/uploads/2024/05/Wazuh-Detecting-Web-Attacks_compressed.pdf) — supplementary web-log detection reading; its Apache/Shellshock setup differs from this portfolio.

## Video Tutorials

- [Wazuh — Quick Setup](https://www.youtube.com/playlist?list=PLuvjU3X29_ONcu_WIDbi8HTKXESRTnnl2)
- [Wazuh — Detailed Setup](https://youtu.be/q84m_C5rJ5k)
- [LimaCharlie](https://www.youtube.com/playlist?list=PLO8_Yc4h5cIoskxKBo6uz2Q4RIloiiMq0)
- [Suricata](https://www.youtube.com/playlist?list=PLFqw30a25lWTuo_WLAUSfWEwe5RNDLsBA)
- [Zeek](https://youtu.be/WBid7AZ5w4A)
- [Prometheus](https://www.youtube.com/playlist?list=PLrMP04WSdCjrL4OBnaqXRy8X3XEd7ZrKf)
