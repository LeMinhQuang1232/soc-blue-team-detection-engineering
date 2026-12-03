# SIEM Projects

This folder contains projects related to SIEM deployment, log onboarding, alert validation, threat hunting, and detection engineering.

## Projects

1. [Wazuh Log Onboarding](./wazuh-log-onboarding/)
   - Windows and Ubuntu agent deployment
   - Windows Security and Sysmon telemetry
   - Linux authentication and Nginx log collection

2. [Wazuh Detection Engineering](./wazuh-detection-engineering/)
   - Custom Wazuh rules
   - Authentication attack detections
   - Suspicious PowerShell detection
   - Web attack pattern detection
   - MITRE ATT&CK mapping
   - Incident investigation reports

## Learning Flow

1. Collect logs.
2. Build detections.
3. Validate alerts.
4. Investigate incidents.

## Related Integrated Project

[A13 — Integrated Intrusion Detection, Correlation and Automated Response](../06-integrated-idps/a13-idps-lab/) extends the portfolio’s SIEM collection and detection engineering in a separate four-VM Wazuh + ELK lab. Its architecture, versions, run IDs and evidence belong to Project 8; the earlier project results remain separate.
