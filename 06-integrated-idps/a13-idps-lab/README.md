# A13 — Integrated Intrusion Detection, Correlation and Automated Response

## Overview

I built A13 as a four-VM IDPS coursework project at the University of Information Technology (UIT). It combines endpoint and network telemetry, a Python detection and correlation runner, Wazuh Manager, the Elastic Stack, and temporary containment on pfSense.

The project follows one workflow:

**Collect evidence → detect behavior → correlate an incident → apply the run policy → verify containment → recover and evaluate.**

The historical experiments cover S1–S6: reconnaissance, SSH authentication attacks, object-level authorization abuse, DNS tunneling-like traffic, an upload-to-beacon sequence, and a multistage campaign. The published results retain missed detections and separate validation from test runs.

## What I Built

* A segmented USER, DMZ, and SOC environment, with the DMZ application and SOC services on separate Ubuntu VMs.
* Signature, anomaly, and specification checks with source references, frozen baselines, run IDs, and explicit evaluation targets.
* A stateful campaign check linking reconnaissance, seeded SSH activity with file impact/FIM, and verified web-record modification.
* Two Logstash routes: Wazuh alerts and direct A13 incident/response/verification events.
* A restricted SSH response path to pfSense, including table membership, bounded TTLs, verification records, and rollback.
* A documented evidence set covering successful runs, normal controls, misses, tuning, endpoint visibility, and offline reassembly checks.

## Architecture

```mermaid
flowchart TB
    HOST["Administration host: 192.168.30.20"]
    subgraph LAB["Four-VM A13 lab"]
        PF["VM1: pfSense gateway and enforcement"]
        WIN["VM2: Windows endpoint 192.168.10.10"]
        DMZ["VM3: Ubuntu DMZ 192.168.20.10"]
        SOC["VM4: Ubuntu SOC 192.168.30.10"]
        WIN <-->|"USER gateway 192.168.10.1"| PF
        DMZ <-->|"DMZ gateway 192.168.20.1"| PF
        SOC <-->|"SOC gateway 192.168.30.1"| PF
    end
    HOST <-->|"SOC Host-Only network; SSH administration"| SOC
```

The diagram shows network attachment, not permission to bypass the firewall. USER↔DMZ and USER/DMZ↔SOC traffic is routed through pfSense. The administration host reaches SOC directly on the Host-Only subnet and has no default gateway on that adapter.

Read the [architecture and traffic planes](docs/architecture.md) and the [telemetry pipeline](docs/telemetry-pipeline.md) for protocols, log paths, and visibility boundaries.

## Results at a Glance

The selected SOC backup contains **18 runs**, organized into **nine focus/purpose/baseline groups**. S1, S2, and S4 each retain a false negative in the original-baseline test group. The S4 retest uses a different baseline. S5 has one positive test and two negative validation controls; those controls are not added to its test denominator.

A complete S6 campaign produced the target incident and a pfSense response record. Its negative control produced component incidents without an S6 campaign incident. These are bounded lab results, not a production detection-rate estimate.

See the [selected runs and grouped metrics](evaluation/README.md), [tuning analysis](evaluation/tuning-and-misses.md), and [measurement limits](evaluation/measurement-notes.md).


![Kibana view of the selected positive and negative campaign runs](screenshots/10-kibana/A13-KIB-06__saved-dashboard-overview__290.png)

**Figure 290. Kibana view of the selected positive and negative campaign runs.**

The dashboard presents the two S6 review runs in an absolute time range. It brings detection, incident, response, and verification records into one view. The displayed document total is a query result, not a count of independent attacks; the underlying experiment labels and source evidence remain in the evaluation pages.

## Project Guide

| Read this | Purpose |
|---|---|
| [Technical report](report.md) | A concise explanation of the design, experiments, findings, and limits |
| [Four-VM deployment](docs/deployment.md) | Device roles, configuration order, and readiness checks |
| [Detection and correlation](docs/detection-engine.md) | Implemented gates, baseline fields, and incident conditions |
| [Run workflow](docs/run-workflow.md) | Begin, watch, execute, end, confirm, and evaluate |
| [S1–S6 scenario index](scenarios/README.md) | Each scenario's behavior, controls, evidence, and interpretation |
| [Containment and recovery](docs/active-response.md) | Policy gates, pfSense enforcement, fresh connections, and rollback |
| [Kibana investigation](docs/kibana-investigation.md) | Queries and cross-layer event comparison |
| [Evidence index](screenshots/evidence-index.md) | Image IDs, run scope, provenance, and links |
| [Source and configuration inventory](src/README.md) | Recovered SOC source versus guide-derived reference files |
| [Report downloads](reports/README.md) | English DOCX and PDF versions of the technical report |

## What I Learned

* A component alert and a completed campaign answer different questions; both need an explicit evaluation target.
* App/access-log pairing makes an upload-to-beacon explanation stronger than periodic traffic alone, but it does not create a second endpoint.
* Baseline tuning can recover a known miss while leaving normal-traffic behavior unmeasured.
* A response command needs PF and fresh-client verification, and an expiry observation needs a sampling bound.

## Relationship to Earlier Projects

A13 builds on the repository's [SIEM](../../01-siem/), [network-security](../../03-network-security/), and [incident-response](../../05-incident-response/) work. It has its own four-VM architecture and evidence set. The older projects' LimaCharlie containment, Zeek analysis, and native Wazuh GUI are not silently carried into A13's core stack.

## Evidence and Scope

All test traffic stayed inside the owned lab. Suricata operated as a passive IDS; pfSense provided network enforcement. The upload fixture was not stored or executed, DNS payloads were synthetic, and the SSH success used a prepared lab credential.

Current configuration screenshots, historical run evidence, and later archive imports are identified separately. The native Wazuh GUI was opened for a December 3 status review; Kibana is the core historical investigation interface. See [evidence boundaries](docs/evidence-boundaries.md).

The public project contains 331 unchanged screenshots and field-selected results. Private backups, raw credential-bearing process logs, and `supporting-private` are excluded.
