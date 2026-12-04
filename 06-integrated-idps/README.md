# Integrated IDPS Projects

End-to-end lab projects connecting telemetry collection, threat detection, incident correlation, automated response and evidence-based evaluation.

## Project Overview · A13

### [Project 08 — Integrated Intrusion Detection, Correlation and Automated Response](a13-idps-lab/)

A13 implements and evaluates an integrated IDPS across 4 virtual machines in separate USER, DMZ and SOC networks. Wazuh Manager, a Python runner and 2 ELK ingestion routes support 6 scenario groups, S1–S6.

| Area | Implementation |
| :--- | :--- |
| Collection | Host, network and application telemetry for cross-source analysis |
| Detection | Signature, anomaly and specification checks with incident correlation |
| Response | Restricted pfSense containment with TTL, verification and rollback |
| Evaluation | Selected run metrics, retained missed detections and screenshots linked to their run scope |

## Documentation Guide

Follow the documentation from system design to experimental results:

1. **[Project overview](a13-idps-lab/README.md)** — Objectives, scope and implementation summary.
2. **[Architecture](a13-idps-lab/docs/architecture.md)** — Components, network layout and data flows.
3. **[Scenario analyses](a13-idps-lab/scenarios/README.md)** — S1–S6 workloads and observed behavior.
4. **[Evaluation](a13-idps-lab/evaluation/README.md)** — Selected results and measurement limitations.

Use the **[evidence index](a13-idps-lab/screenshots/evidence-index.md)** to locate supporting screenshots and their associated runs.

[← Portfolio home](../README.md)
