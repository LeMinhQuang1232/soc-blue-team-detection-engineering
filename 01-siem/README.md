# SIEM Projects

Lab projects connecting SIEM deployment, log onboarding, detection engineering, alert validation and threat hunting.

## Project Overview

### [Wazuh Log Onboarding](wazuh-log-onboarding/)

This project establishes the collection foundation by deploying Wazuh agents on Windows and Ubuntu systems. It brings endpoint, authentication and web-server logs into the SIEM for subsequent detection and investigation.

| Area | Implementation |
| :--- | :--- |
| Deployment | Wazuh agent installation on Windows and Ubuntu |
| Windows Telemetry | Windows Security events and Sysmon logs |
| Linux Telemetry | Authentication events and Nginx access logs |
| Purpose | Establish log visibility for detection development and incident investigation |

### [Wazuh Detection Engineering](wazuh-detection-engineering/)

This project builds on the collected telemetry with custom Wazuh rules. Detection tests cover authentication attacks, suspicious PowerShell activity and web attack patterns supported by MITRE ATT&CK mapping and incident investigation reports.

| Area | Implementation |
| :--- | :--- |
| Rule Development | Custom Wazuh rules for selected attack behaviors |
| Authentication | Authentication attack detections |
| Endpoint Activity | Suspicious PowerShell detection |
| Web Activity | Web attack pattern detection |
| Investigation | Alert validation, MITRE ATT&CK mapping and incident reports |

## How the Projects Connect

Log onboarding establishes the telemetry needed for detection engineering. Custom rules turn selected events into alerts, which are then validated and investigated to assess detection behavior and explain the observed activity.

## Documentation Guide

Follow the documentation from collection to incident investigation:

1. **[Log onboarding overview](wazuh-log-onboarding/README.md)** — Agent deployment and Windows, Linux and Nginx log collection.
2. **[Detection engineering overview](wazuh-detection-engineering/README.md)** — Custom rules, detection tests, ATT&CK mapping and investigation reports.

The learning flow is: **collect logs → build detections → validate alerts → investigate incidents**. Threat hunting uses the available telemetry to examine suspicious activity beyond individual alerts.

## Related Integrated Project

**[A13 — Integrated Intrusion Detection, Correlation and Automated Response](../06-integrated-idps/a13-idps-lab/)** extends the portfolio’s SIEM collection and detection engineering through a separate four-VM Wazuh + ELK lab.

A13 is **Project 08**. Its architecture, versions, run IDs and evidence are documented independently and its results remain separate from those of these projects.

[← Portfolio home](../README.md)
