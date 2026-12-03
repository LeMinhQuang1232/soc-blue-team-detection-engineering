# Troubleshooting and Operational Limits

| Symptom | Check | Interpretation / action |
|---|---|---|
| No SSH authentication events | PF profile, filterlog, then canonical DMZ auth.log | Default deny prevents the target service from seeing the attempt. Use the documented observation profile for the controlled test. |
| No S6 incident but S2/S3 components exist | Recon gate, ordered impact/FIM join, 600-second bound, selected target | Component detection does not satisfy the campaign contract. Preserve the target TN/FN result. |
| No Kibana result | Data view, absolute dates, run ID, route and source files | Archives are not all indexed. A later review import needs a separate index and import metadata. |
| Wazuh GUI is empty | Native index inventory, date range, Filebeat state | Native Wazuh Indexer is not the Elasticsearch backend used by A13. |
| Indexer cannot bind 9200/9300 | `sudo ss -lntp` and active services | Elasticsearch and Wazuh Indexer share these default ports in this installation. Stop the alternate stack before switching. |
| Dashboard returns 503 after start | Service logs, indexer HTTPS and readiness | Active systemd state can precede application readiness. HTTP 401 from the indexer shows a responding authenticated endpoint, not a successful login. |
| DNS/apt reports temporary name-resolution failure | Default route, pfSense update policy, configured resolver | Repair the installation path before retrying package installation. This is separate from scenario DNS behavior. |
| Clock is offset | `chronyc sources -v`, `chronyc tracking`, Windows time, PF clock | Synchronize before a new run. A later corrected clock does not rewrite earlier source timestamps. |
| PF table is present but connection succeeds | Rule order, relevant source/destination, preexisting state, fresh connection | Membership is not enforcement proof. Check PF counters/state and a newly opened permitted service flow. |
| PF table is absent but SSH still fails | Observation profile and default deny | Validate recovery before restoring default SSH deny. |
| EVE JSON parse errors | Line-numbered parse review and retained raw file | The recorded check found three malformed lines out of 13,171. Preserve the caveat instead of silently discarding it. |

## Switching Back to the Core ELK Stack

On the recorded 3.8 GiB SOC VM, the native GUI review temporarily stopped Elasticsearch, Logstash and Kibana to free resources and avoid port collisions. The core stack can be restored from the SOC console after the GUI review:

```bash
sudo systemctl stop wazuh-dashboard wazuh-indexer
sudo systemctl start elasticsearch
systemctl is-active elasticsearch
curl -fsS http://127.0.0.1:9200/
sudo systemctl start logstash kibana
systemctl is-active wazuh-manager logstash kibana
curl -sS -o /dev/null -w 'KIBANA_HTTP=%{http_code}\n' http://127.0.0.1:5601/
```

Wait for Elasticsearch to answer before starting its dependents. Kibana may return 503 while initializing, then a ready HTTP response. Restore Filebeat only to its documented pre-review state; do not start it blindly against the wrong backend. Wazuh Manager remains the collector during this switch. These are operational instructions, not a claim that restoration has been executed by the package.

## Known Quality Boundaries

A Suricata stats snapshot showed 3,526 kernel packets and zero kernel drops; that does not establish zero loss throughout every experiment. The DMZ clock was substantially offset before correction. Current NTP screenshots demonstrate later state, while event/receipt timestamps and explicit review windows constrain historical comparisons.

The finite runner watch process is not a persistent, crash-resilient correlation service. A reboot can leave application services, run state, or response metadata requiring reconciliation. Check PF status and clear only the run-owned response before beginning a new experiment.

[Back to the project overview](../README.md).
