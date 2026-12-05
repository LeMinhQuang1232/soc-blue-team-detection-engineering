# A13 — Integrated Intrusion Detection, Correlation and Automated Response

## Overview

I built A13 as a four-VM IDPS coursework project at the University of Information Technology (UIT) bringing together endpoint and network telemetry, Wazuh Manager, a Python detection and correlation runner, the Elastic Stack and temporary containment through pfSense.

The project connects evidence collection, detection, response and evaluation through a single workflow:

**Collect evidence → detect behavior → correlate an incident → apply the run policy → verify containment → recover and evaluate.**

The recorded S1–S6 scenarios cover reconnaissance, SSH authentication attacks, object-level authorization abuse, DNS tunneling-like traffic, an upload-to-beacon sequence and a multistage campaign with missed detections retained in the results and validation runs reported separately from tests.

## What I Built

- A segmented USER, DMZ and SOC environment that places the DMZ application and SOC services on separate Ubuntu VMs.
- Signature, anomaly and specification checks supported by source evidence, frozen baselines, run IDs and clearly defined evaluation targets.
- Stateful campaign correlation that connects reconnaissance with seeded SSH activity, file impact and FIM evidence and verified web-record modification.
- Two Logstash routes that separate Wazuh alerts from direct A13 incident, response and verification records.
- A restricted SSH response path to pfSense that supports table-membership checks, bounded TTL settings, verification records and rollback.
- A documented evidence collection covering successful runs, normal controls, misses, tuning, endpoint visibility and offline reassembly checks.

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

    HOST <-->|"SOC Host-Only network: SSH administration"| SOC
```

The diagram shows how the lab networks connect with traffic between USER and DMZ and between either zone and SOC, routed through pfSense under the configured firewall policy. The administration host reaches SOC directly through the Host-Only subnet with no default gateway configured on that host adapter.

The [architecture and traffic flow](docs/architecture.md) and [telemetry pipeline](docs/telemetry-pipeline.md) pages describe the protocols and log paths used by these connections together with the visibility available at each collection point.

## Results at a Glance

The evaluation covers **18 runs selected from the SOC backup**, organized into **9 groups by focus, purpose, baseline** and retains the original-baseline false negatives for S1, S2 and S4. The S4 retest uses a separate baseline, while S5's single positive test is reported separately from its 2 negative validation controls so that those controls are not added to the test denominator.

The complete S6 campaign produced the target incident and a pfSense response record, while its negative control retained component incidents without producing an S6 campaign incident. These findings describe the recorded lab runs and do not provide an estimate of production detection rates.

The [selected runs and grouped metrics](evaluation/README.md), [tuning analysis](evaluation/tuning-and-misses.md) and [measurement limits](evaluation/measurement-notes.md) explain the results and the conditions under which they were obtained.

<p align="center">
  <img src="screenshots/10-kibana/A13-KIB-06__saved-dashboard-overview__290.png" alt="Kibana dashboard covering the selected positive and negative S6 campaign runs">
</p>

<p align="center"><strong>Figure 290. Kibana view of the selected positive and negative campaign runs.</strong></p>

The dashboard combines detection, incident, response and verification records from the 2 selected S6 review runs within an absolute time range. Its document total represents matching records rather than independent attacks with the underlying experiment labels and source evidence preserved in the evaluation pages.

## Project Guide

| Page | Purpose |
|---|---|
| [Technical report](report.md) | Explains the design, experiments, findings and limitations |
| [Four-VM deployment](docs/deployment.md) | Describes device roles, configuration order and readiness checks |
| [Detection and correlation](docs/detection-engine.md) | Explains the implemented thresholds, baseline fields and incident conditions |
| [Run workflow](docs/run-workflow.md) | Describes how to begin, watch, execute, end, confirm and evaluate a run |
| [S1–S6 scenario index](scenarios/README.md) | Presents each scenario's behavior, controls, evidence and interpretation |
| [Containment and recovery](docs/active-response.md) | Explains response-policy conditions, pfSense enforcement, fresh-connection checks and rollback |
| [Kibana investigation](docs/kibana-investigation.md) | Provides queries for investigating and comparing events across processing layers |
| [Evidence index](screenshots/evidence-index.md) | Lists image identifiers, run scope, provenance and supporting evidence links |
| [Source and configuration inventory](src/README.md) | Identifies code recovered from SOC and reference files reconstructed from the guides |

## What I Learned

- A component alert and a completed campaign need separate evaluation targets because they describe different outcomes.
- Matching application and access-log records strengthens upload-to-beacon correlation, while the two actors in S5 still represent activity on 1 endpoint.
- Tuning can restore detection of a known missed variant without establishing how the change affects normal traffic.
- A response command needs PF observations and fresh-client verification, while entry removal must be reported within the interval between the last present and first absent checks.

## Relationship to Earlier Projects

A13 builds on the repository's [SIEM](../../01-siem/), [network-security](../../03-network-security/) and [incident-response](../../05-incident-response/) work while maintaining its own four-VM architecture and evidence collection. The LimaCharlie containment, Zeek analysis and native Wazuh GUI workflows from those earlier projects remain separate from A13's core stack.

## Evidence and Scope

All scenario traffic stayed within the owned lab, where Suricata operated as a passive IDS and pfSense provided network enforcement. The upload fixture was neither stored nor executed, DNS payloads were synthetic and the successful SSH login used a prepared lab credential.

Historical run evidence, current configuration checks and later archive imports are documented separately in the [evidence boundaries](docs/evidence-boundaries.md) page. The native Wazuh GUI was used for a December 3 status review, while Kibana remains the core interface for investigating the historical scenario results.

The public project contains **331 unchanged screenshots** and selected fields exported from the recorded results, while private backups, raw credential-bearing process logs and `supporting-private` remain excluded.
