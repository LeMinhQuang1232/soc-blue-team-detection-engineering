# Telemetry Collection and ELK Pipeline

The runner reads received evidence on SOC. Wazuh handles collection, decoding, base alerts, and FIM; the Python runner adds the experiment-specific feature and campaign logic.

```mermaid
flowchart TB
    AG["Windows and DMZ agents"] -->|"TCP 1514 via pfSense"| MGR["Wazuh Manager on SOC"]
    PF["pfSense filterlog"] -->|"UDP 514 to SOC rsyslog file"| MGR
    MGR -->|"Archives and FIM alerts"| RUN["A13 runner"]
    RUN -->|"Detection through custom.jsonl"| MGR
    MGR -->|"alerts.json: pipeline a13"| LS["Logstash"]
    RUN -->|"Incident, response and verification: a13_scenario"| LS
    LS --> ES["Elasticsearch a13-events indexes"]
    ES --> KIB["Kibana investigation and dashboards"]
```

## Inputs and Outputs

| Source or output | Canonical location | Use |
|---|---|---|
| pfSense syslog | SOC `/var/log/a13/pfsense.log` | Permitted/denied traffic and rule context |
| SSH authentication | DMZ `/var/log/auth.log` | Failed and accepted logins |
| HTTP access | DMZ `/var/log/nginx/a13-access.jsonl` | Method, URI, actor, request ID, status, response bytes |
| Application audit | DMZ `/var/log/a13/app-audit.jsonl` | Ownership, before/after records, upload metadata |
| SSH impact | DMZ `/var/log/a13/ssh-impact.jsonl` | Synthetic file path/hash and session context |
| Suricata | DMZ `/var/log/suricata/eve.json` | Alerts and network observations at the DMZ NIC |
| Manager archive | `/var/ossec/logs/archives/archives.json` | Received records, including non-alerting inputs |
| Custom detection | SOC `/var/log/a13/custom.jsonl` | Runner output wrapped by Wazuh rule 110101 |
| Direct events | SOC `/var/log/a13/scenario-direct.jsonl` | Incidents, responses, and verification |

Pipeline `a13` reads only Manager `alerts.json`. Pipeline `a13_scenario` reads the direct JSONL file. Both write `a13-events-*` with a deterministic document ID based on the promoted A13 event ID where present. The original Wazuh record remains nested for comparison.


![Direct scenario-event Logstash route](../screenshots/14-vm-configuration/A13-CFG-14__scenario-direct-pipeline__068.png)

**Figure 068. Direct scenario-event Logstash route.**

The input is the scenario-direct JSONL file, not Manager alerts. This explains why an A13 incident or verification document can appear in Kibana without a matching native Wazuh alert of the same kind. Sending the same output through both routes would introduce duplication.

## Normalization and Identity

The normalizer filters source Agent/location and keeps `raw_event`, a fingerprint `raw_id`, parsed fields, `timestamp_utc`, and `time_basis`. It excludes its own custom-detection input to avoid feedback. It does not require every source type to provide a user, process, URI, and port.

A normalized `raw_id`, a Wazuh `id`, an emitted A13 `event_id`, and an Elasticsearch `_id` serve different purposes. HTTP `request_id` links one client request to app/Nginx records. Sysmon `ProcessGuid` links process/network observations; an HTTP request needs an additional verified join before it can be assigned to a process.


![App and Nginx observations of HTTP requests](../screenshots/02-telemetry/A13-TEL-02__app-and-nginx-normalized-request-pairs__085.png)

**Figure 085. App and Nginx observations of HTTP requests.**

The paired source records describe different views of the same request. Matching actor, method, URI, status, source/target, and request ID adds context; it does not create two independent HTTP requests. This distinction is required by S5 and by the request-coverage calculation.

## Time and Ingest

App/Nginx events can carry source timestamps. SSH and FIM records may use Manager receipt time when the normalized source has no unambiguous UTC field. Preserve that distinction when ordering a campaign.

The alert pipeline uses the Wazuh timestamp for `@timestamp`; the direct pipeline uses runner emission time. `ingest_delay_ms` therefore has different starting points across the two routes. Its percentile is not automatically endpoint-to-screen latency.

Persistent sincedb, valid JSON-line boundaries, and stable event IDs are part of ingestion control. A current Reader implementation can drain an old inode during a live watch, but it is not a durable streaming checkpoint with guaranteed restart recovery.

[Wazuh's server integration guide](https://documentation.wazuh.com/current/integrations-guide/elastic-stack/index.html) documents the alerts-to-Logstash pattern. The A13 direct route is a project-specific addition.

[Back to the project overview](../README.md).
