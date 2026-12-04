# Adversary Emulation

Safe, controlled lab projects connecting repeatable test execution, telemetry validation and ATT&CK-aligned detection testing without deploying real malware.

## Project Overview

### [Safe Adversary Emulation and ATT&CK-Aligned Detection Testing](safe-adversary-emulation-lab/)

This project defines 8 repeatable test cases within authorized asset boundaries. Each case maps test behavior to MITRE ATT&CK techniques and compares expected telemetry with observed evidence across the lab’s security layers.

| Area | Implementation |
| :--- | :--- |
| Scope and Safety | Rules of engagement, authorized-asset boundaries and VirtualBox snapshot procedures |
| Test Execution | 8 repeatable test cases with MITRE ATT&CK technique mapping |
| Telemetry Validation | Expected-versus-actual matrices covering endpoint, EDR, SIEM, network, web, IDS and firewall evidence |
| Recovery | Cleanup validation, snapshot recovery procedures and troubleshooting records |
| Reuse | A capability matrix supporting test selection in the next purple-team phase |

## Documentation Guide

Follow the documentation from test scope to execution results:

1. **[Project overview](safe-adversary-emulation-lab/README.md)** — Objectives, scope and test organization.
2. **[Test catalog](safe-adversary-emulation-lab/test-catalog/)** — Reusable definitions for the 8 controlled test cases.
3. **[Full report](safe-adversary-emulation-lab/report.md)** — ATT&CK mapping, telemetry comparisons, supporting evidence, cleanup and troubleshooting.

Use the expected-versus-actual telemetry matrices to review detection coverage and the capability matrix to identify tests suitable for subsequent incident-response validation.

[← Portfolio home](../README.md)
