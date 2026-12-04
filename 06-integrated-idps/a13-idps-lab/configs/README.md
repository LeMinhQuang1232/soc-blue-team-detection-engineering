# Configuration Inventory

This directory groups the A13 configuration examples by host role. The files are based on the lab setup guides and include the documented updates for collection, detection and ELK integration. Apply each example to the relevant VM and merge configuration fragments into the existing setup.

Passwords, Nginx authentication files, private keys and complete pfSense configuration backups are kept outside the public repository.

| Directory | Contents |
|---|---|
| `soc/` | Elasticsearch and Kibana settings, 2 Logstash pipelines, Wazuh collection and detection rules, rsyslog, network and Chrony examples |
| `dmz/` | Nginx proxy and logging settings, dnsmasq configuration, Suricata marker rule, Wazuh inputs, application service, log rotation, network and Chrony examples |
| `windows/` | Sysmon process and network filters plus Wazuh Agent configuration fragments |
| `baselines/` | Selected settings from the original baseline and the baseline adjusted for the S4 retest |

## Applying the Configurations

- **Network settings:** Replace `LAB_INTERFACE` with the actual interface name on the target VM. Check its address, subnet and gateway before applying the netplan configuration.
- **Wazuh:** Merge the supplied fragments into the appropriate sections of the existing `ossec.conf`. Retain the Agent connection settings and other required configuration.
- **Nginx:** Create `/etc/nginx/a13.htpasswd` locally and keep the application backend bound to `127.0.0.1:8080` so remote clients reach it through Nginx. The reference enables Basic Authentication for the record and S5 routes. It forwards the authenticated HTTP user as the application `actor` together with the client address. Request IDs are used to match application audit records with Nginx access-log entries.
- **Logstash:** Enable both `a13` and `a13_scenario` in `pipelines.yml`. Each pipeline uses a separate persistent `sincedb` file to record its position in the input log.

### Logstash Inputs

| Pipeline | Configuration file | Input |
|---|---|---|
| `a13` | [`soc/a13.conf`](soc/a13.conf) | Wazuh alerts from `/var/ossec/logs/alerts/alerts.json` |
| `a13_scenario` | [`soc/a13-scenario.conf`](soc/a13-scenario.conf) | A13 incident, response and verification records from `/var/log/a13/scenario-direct.jsonl` |

The Wazuh alert pipeline forwards records that appear in `alerts.json`. It does not index every event stored in the Manager archives.

## Baseline References

A baseline stores the reference values and thresholds used by the runner. The evaluation documentation uses **B0** and **B1** as shorthand for the following files:

| Label | File | Purpose |
|---|---|---|
| B0 | [`baseline-v1.json`](baselines/baseline-v1.json) | Original baseline settings |
| B1 | [`baseline-s4-posttune.json`](baselines/baseline-s4-posttune.json) | Adjusted baseline used for the S4 retest |

For the S4 retest, `dns_max_label` changed from 44 to 20. The other thresholds remained unchanged.

These files contain selected settings exported from the recorded run baselines. Match them to the evaluation results using `baseline_id`. The original artifact hashes in the run records refer to the complete historical files, rather than these selected exports.

## Validation

Run configuration checks on the relevant VM before restarting services:

- **DMZ:** Validate Nginx with `nginx -t` and Suricata with `suricata -T`.
- **SOC:** Run the Wazuh configuration checks and the installed Logstash configuration-test command using `--config.test_and_exit`.

Check file ownership, directory permissions and the service account’s access to its input logs. After restarting, confirm that the service is running, generate a harmless test event and verify that it reaches the expected collection and analysis path.

[Deployment](../docs/deployment.md) · [Source provenance](../src/source-provenance.json) · [Telemetry pipeline](../docs/telemetry-pipeline.md)
