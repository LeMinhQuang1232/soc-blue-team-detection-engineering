# EDR and Endpoint Security

Endpoint-focused lab projects connecting telemetry collection, behavioral detection, investigation, containment and correlation with SIEM data.

## Project Overview

### [LimaCharlie EDR Detection and Response Lab](limacharlie-edr-lab/)

This project deploys a LimaCharlie sensor to collect endpoint telemetry and investigate PowerShell execution and reconnaissance activity. Endpoint observations are correlated with Sysmon and Wazuh data, while network isolation tests validate containment behavior.

| Area | Implementation |
| :--- | :--- |
| Collection | LimaCharlie sensor deployment and endpoint telemetry collection |
| Detection | Behavioral detection of PowerShell execution and reconnaissance commands |
| Investigation | Process and command analysis including user and privilege inspection |
| Correlation | Cross-source comparison of LimaCharlie, Sysmon and Wazuh evidence |
| Response | Network isolation testing to verify endpoint containment |
| Status | Completed |

## Techniques Covered

The detection tests cover the following behaviors and MITRE ATT&CK techniques:

| Behavior | MITRE ATT&CK |
| :--- | :--- |
| PowerShell execution | T1059.001 |
| Local account discovery | T1087.001 |
| Local group discovery | T1069.001 |
| Network configuration discovery | T1016 |
| Current user discovery | T1033 |

## Documentation Guide

Start with the **[project overview](limacharlie-edr-lab/README.md)** for the lab scope and workflow then follow its documentation through:

1. **Sensor deployment** — Endpoint onboarding and telemetry collection.
2. **Detection and investigation** — PowerShell and reconnaissance tests with supporting endpoint evidence.
3. **SIEM correlation** — Comparison with Sysmon and Wazuh observations.
4. **Containment validation** — Network isolation tests and observed response outcomes.

Use the documented test results and supporting evidence to review detection coverage and containment behavior.

[← Portfolio home](../README.md)
