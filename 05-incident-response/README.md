# Incident Response and Detection Validation

Integrated lab projects connecting controlled incident execution, cross-layer investigation, containment, recovery and detection validation within a complete SOC workflow.

## Project Overview

### [SOC Detection Validation and Incident Response](soc-detection-validation-and-incident-response/)

This project brings together SIEM, EDR and network-security capabilities to execute controlled incidents, investigate evidence across layers and verify response outcomes. Detection gaps are documented through gap analysis, tuning and retesting.

| Area | Implementation |
| :--- | :--- |
| Execution | Controlled incident tests selected from a reusable master test catalog |
| Investigation | Cross-layer triage using Wazuh detections, endpoint telemetry and network evidence |
| Response | LimaCharlie containment actions with recovery verification |
| Validation | Gap analysis, detection tuning and documented retest results |
| Status | Completed with a documented partial network behavioral result |

## How This Project Connects

The workflow builds on the test catalog in [`04-adversary-emulation`](../04-adversary-emulation/), Wazuh detections in [`01-siem`](../01-siem/), LimaCharlie response in [`02-edr-endpoint-security`](../02-edr-endpoint-security/) and network evidence workflows in [`03-network-security`](../03-network-security/).

## Documentation Guide

Follow the documentation from project scope to incident execution and retest:

1. **[Project overview](soc-detection-validation-and-incident-response/README.md)** — Objectives, scope and workflow summary.
2. **[Master test catalog](../04-adversary-emulation/safe-adversary-emulation-lab/test-catalog/)** — Reusable test definitions maintained under adversary emulation.
3. **[Incident test records](soc-detection-validation-and-incident-response/incident-tests/)** — Incident-specific test selection, mapping, execution and retest records.

The master definitions remain in the shared catalog, this project stores the records associated with its selected incidents.

## Related Integrated Project

**[A13 — Integrated Intrusion Detection, Correlation and Automated Response](../06-integrated-idps/a13-idps-lab/)** extends the portfolio’s incident correlation, bounded containment and recovery capabilities through a separate four-VM Wazuh + ELK lab.

A13 is **Project 08**. Its architecture, versions, run IDs and evidence are documented independently and its results remain separate from those of this project.

[← Portfolio home](../README.md)
