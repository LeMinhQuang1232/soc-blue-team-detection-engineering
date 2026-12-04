# Telemetry Collection and ELK Pipeline

Wazuh collects and decodes telemetry, produces base alerts and records file integrity changes while the Python runner reads the evidence received on SOC to calculate scenario-specific features and correlate events into incidents. Their outputs reach Elasticsearch through 2 Logstash pipelines allowing Kibana to present Wazuh alerts alongside the runner's incident, response and verification records.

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

The collection paths below identify the canonical sources used by the lab and the files that connect the runner to Wazuh and Logstash.

| Source or output | Canonical location | Purpose |
|---|---|---|
| pfSense syslog | SOC `/var/log/a13/pfsense.log` | Permitted and denied traffic including firewall rule context |
| SSH authentication | DMZ `/var/log/auth.log` | Failed and accepted authentication attempts |
| HTTP access | DMZ `/var/log/nginx/a13-access.jsonl` | Request method, URI, actor, request ID, status and response bytes |
| Application audit | DMZ `/var/log/a13/app-audit.jsonl` | Record ownership, before-and-after values and upload metadata |
| SSH impact | DMZ `/var/log/a13/ssh-impact.jsonl` | Synthetic file path and hash together with session context |
| Suricata | DMZ `/var/log/suricata/eve.json` | Alerts and network observations from traffic reaching the DMZ adapter |
| Manager archive | SOC `/var/ossec/logs/archives/archives.json` | Received records including inputs that do not generate alerts |
| Custom detection | SOC `/var/log/a13/custom.jsonl` | Runner detections collected by Wazuh and associated with rule `110101` |
| Direct events | SOC `/var/log/a13/scenario-direct.jsonl` | Incident, response and verification records sent directly to Logstash |

Pipeline `a13` reads the Manager's `/var/ossec/logs/alerts/alerts.json` while `a13_scenario` reads `/var/log/a13/scenario-direct.jsonl`. Both pipelines write to `a13-events-*` and use the promoted A13 event ID when available to construct deterministic document identifiers. For Wazuh-derived documents, the original Wazuh record remains nested within the indexed document for comparison.

<p align="center">
  <img src="../screenshots/14-vm-configuration/A13-CFG-14__scenario-direct-pipeline__068.png" alt="Logstash pipeline reading the direct scenario-event file">
</p>

<p align="center"><strong>Figure 068. Direct scenario-event Logstash route.</strong></p>

The configuration reads the scenario-direct JSONL file independently of Manager alerts which explains why an A13 incident or verification record can appear in Kibana without a corresponding native Wazuh alert of the same kind. Keeping each output on its assigned route also avoids sending the same record through both pipelines.

## Normalization and Event Identity

The normalizer selects records by source Agent and log location, retaining the original event in `raw_event` alongside its `raw_id` fingerprint, parsed fields, `timestamp_utc` and `time_basis`. It excludes the runner's own custom-detection input to prevent feedback while allowing each source to contribute the fields it actually provides rather than requiring every record to contain a user, process, URI and port.

The normalized `raw_id`, Wazuh `id`, emitted A13 `event_id` and Elasticsearch `_id` identify records at different processing stages and should remain distinct during investigation. For HTTP traffic, `request_id` connects the application and Nginx observations of a single client request while Sysmon `ProcessGuid` connects process and network observations on the endpoint. Assigning an HTTP request to a particular process still requires an additional verified correlation.

<p align="center">
  <img src="../screenshots/02-telemetry/A13-TEL-02__app-and-nginx-normalized-request-pairs__085.png" alt="Paired application and Nginx observations of HTTP requests">
</p>

<p align="center"><strong>Figure 085. Paired application and Nginx observations of HTTP requests.</strong></p>

The application and Nginx records provide complementary views of the same request with matching actor, method, URI, status, source, target and request ID helping establish the relationship. These paired observations add context without representing 2 independent HTTP requests, a distinction used by both the S5 correlation logic and the request-coverage calculation.

## Timestamps and Ingestion

Application and Nginx records can provide source timestamps while SSH and FIM records may use Manager receipt time when the normalized input lacks an unambiguous UTC timestamp. Campaign ordering therefore needs to account for the recorded `time_basis` as well as the timestamp value so that source activity and receipt times are not treated as equivalent.

The alert pipeline assigns `@timestamp` from the Wazuh timestamp whereas the direct pipeline uses the runner's emission time. As a result, `ingest_delay_ms` has different starting points across the 2 routes and its percentiles must be interpreted within that timing context rather than automatically presented as endpoint-to-screen latency.

Ingestion control also depends on persistent Logstash sincedb files, complete JSON-line boundaries and stable event identifiers. During an active watch, the runner's current Reader implementation can finish reading the old file after rotation but that behavior does not provide a durable streaming checkpoint or guarantee recovery after a restart.

The [Wazuh server integration guide](https://documentation.wazuh.com/current/integrations-guide/elastic-stack/index.html) describes the alerts-to-Logstash pattern which A13 extends with its project-specific direct route for incident, response and verification records.

[Back to the project overview](../README.md).
