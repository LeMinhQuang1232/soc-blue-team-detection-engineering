# Configuration Inventory

These files consolidate configuration examples from the supplied guides. They are **reviewable references and fragments**, not a full export of every installed configuration. No certificate keys, htpasswd database, SSH private key, password, or pfSense `config.xml` is included.

| Directory | Files and purpose |
|---|---|
| `soc/` | Elasticsearch/Kibana loopback settings; two Logstash pipelines; Wazuh localfile/global snippets and JSON/SSH rules; rsyslog, static network and Chrony examples |
| `dmz/` | Nginx proxy/auth/logging, dnsmasq zone, marker rule, Wazuh localfiles, app service, rotation, static network and Chrony examples |
| `windows/` | Sysmon process/network filters and Wazuh Agent snippets |
| `baselines/` | Field-selected frozen B0/B1 values with explicit export provenance |

## Merge and Validate

* Replace `LAB_INTERFACE` with the observed adapter name. Preserve the documented addresses/subnets; do not apply netplan examples blindly to the administration host.
* Merge Wazuh snippets into the appropriate existing sections. They are not complete `ossec.conf` replacements.
* Create the Nginx Basic Authentication file locally. Keep app backend bound to loopback. Nginx overwrites the actor/source headers before forwarding; clients cannot become another actor by supplying a header alone.
* The consolidated Nginx reference protects both record routes and S5 lab routes. It includes the guide's actor/request-ID additions, and is not claimed as a byte-identical historical file.
* The alert pipeline reads `alerts.json`; it does not ingest all `archives.json`. The direct pipeline reads `scenario-direct.jsonl`. Keep both listed in `pipelines.yml` with separate sincedb paths.
* The baseline exports preserve the gates used for analysis. They omit unrelated source metadata and are not byte-identical complete historical baselines. Use their included provenance to distinguish them from the original hashes in run exports.

Check syntax with the installed component before restarting it: `nginx -t`, `suricata -T`, Wazuh analysis/config checks, and the installed Logstash configuration-test command. Validate permissions and group access to the logs. The publication's static checks do not claim those services were re-deployed in the review workspace.

[Deployment](../docs/deployment.md) · [Source provenance](../src/source-provenance.json) · [Pipeline explanation](../docs/telemetry-pipeline.md)
