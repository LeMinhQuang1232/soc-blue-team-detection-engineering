# Troubleshooting and Operational Limits

The checks below help distinguish configuration and collection problems from the detection outcomes recorded during a scenario. Review the relevant traffic path, source evidence and run settings before interpreting a missing alert or failed connection.

## Common Symptoms and Checks

| Symptom | What to check | Interpretation and recommended action |
| :--- | :--- | :--- |
| No SSH authentication events | Firewall profile, pfSense filterlog and the canonical DMZ `/var/log/auth.log` | The default SSH deny can block a connection before it reaches the target service so use the documented observation profile when the controlled test requires authentication events. |
| No S6 incident although S2/S3 components are present | Reconnaissance gate, ordered impact/FIM join, 600-second campaign window and selected evaluation target | Component detections alone do not satisfy the S6 campaign contract so retain the selected target’s TN or FN result rather than treating those components as a successful campaign detection. |
| No results in Kibana | Data view, absolute time range, Run ID, ingestion route and source files | Not every archive record is indexed in Elasticsearch and any later review import must use a separate index with metadata identifying the import. |
| No data in the Wazuh GUI | Native index inventory, selected time range and Filebeat state | The native Wazuh Indexer uses a different data store from the Elasticsearch backend used by A13 so an empty native view does not establish that the A13 records are missing. |
| Indexer cannot bind to ports 9200 or 9300 | Listening processes with `sudo ss -lntp` and the active service list | Elasticsearch and Wazuh Indexer use the same default ports in this installation so stop the alternate stack before switching backends. |
| Dashboard returns HTTP 503 after startup | Service logs, indexer HTTPS access and application readiness | A service can report `active` before the application is ready while HTTP 401 from the indexer confirms that the endpoint responds and requires authentication rather than proving a successful login. |
| DNS or apt reports a temporary name-resolution failure | Default route, pfSense update policy and configured resolver | Restore the routing, access and name-resolution path needed for installation before retrying package operations, keeping this issue separate from the DNS behavior evaluated in a scenario. |
| System clock is offset | `chronyc sources -v`, `chronyc tracking`, Windows time status and the pfSense clock | Synchronize the systems before starting a new run while retaining the original timestamps in historical evidence because a later clock correction does not rewrite them. |
| PF table contains the source but a connection still succeeds | Rule order, source and destination addresses, existing states and a fresh connection attempt | Table membership alone does not prove enforcement so inspect PF counters and state alongside a newly opened connection to a service permitted by the active profile. |
| PF entry is absent but SSH still fails | Observation profile and the default SSH deny | Verify recovery while the controlled SSH exception is still enabled then restore the default deny after the recovery check is complete. |
| EVE JSON parsing reports errors | Line-numbered parsing results and the retained raw file | The recorded check found 3 malformed lines among 13,171 lines which must remain documented as a data-quality limitation rather than being silently discarded. |

## Switching Back to the Core ELK Stack

During the native Wazuh GUI review, Elasticsearch, Logstash and Kibana were temporarily stopped on the recorded 3.8 GiB SOC VM to free resources and avoid port conflicts. To restore the core ELK stack afterward, use the SOC console to stop the native dashboard and indexer then start Elasticsearch and check its readiness:

```bash
sudo systemctl stop wazuh-dashboard wazuh-indexer
sudo systemctl start elasticsearch
systemctl is-active elasticsearch
curl -fsS http://127.0.0.1:9200/
```

Wait until Elasticsearch responds successfully before starting Logstash and Kibana, repeating the readiness check if the service is still initializing:

```bash
sudo systemctl start logstash kibana
systemctl is-active wazuh-manager logstash kibana
curl -sS -o /dev/null -w 'KIBANA_HTTP=%{http_code}\n' http://127.0.0.1:5601/
```

Kibana may initially return HTTP 503 while its application initializes so check again once startup has progressed. Restore Filebeat only to its documented pre-review state and confirm its intended backend before enabling it.

Wazuh Manager remains the collector during this switch while the dashboard and indexing services determine which stored data can be searched through each interface. These commands describe the restoration procedure and do not establish that restoration has already been performed.

## Known Quality Boundaries

One Suricata statistics snapshot recorded 3,526 kernel packets with zero kernel drops which supports that observation interval but does not establish loss-free capture across every experiment. The DMZ clock was also substantially offset before correction so historical comparisons must account for source-event timestamps, receipt timestamps and the explicitly recorded review windows while current NTP screenshots describe the later synchronization state.

The runner’s finite watch process does not provide persistent, crash-resilient correlation and a reboot may leave application services, run state or response metadata requiring review and reconciliation. Before starting another experiment, inspect PF status, identify any remaining response entry and clear it only after confirming the run that owns it.

[← Back to the project overview](../README.md)
