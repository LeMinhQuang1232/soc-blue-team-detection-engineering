# Four-VM Deployment and Readiness

This is the deployment sequence for the A13 lab, adapted from the supplied installation guide and checked against the configuration screenshots. The files in [configs](../configs/README.md) are mergeable examples. They do not replace existing whole-system configuration without review.

## 1. Create the Network Attachments

Create `A13_USER` and `A13_DMZ` as Internal Networks and `A13_SOC` as Host-Only. Set the host's SOC adapter to `192.168.30.20/24`, disable its DHCP service, and leave its default gateway empty.

pfSense has four adapters: NAT/WAN, USER, DMZ, and SOC. Windows has one USER adapter. DMZ has one DMZ adapter. SOC has one SOC adapter. Match pfSense interfaces to adapter MAC addresses instead of assuming an `emX` name.

The recorded Windows endpoint is Server 2022. The DMZ configuration review identifies Ubuntu 24.04 LTS. Use guest resources that the host can actually sustain and retain an independent backup of a USB-hosted VDI.

## 2. Establish Routing, Time, and Access

Assign the addresses in the [architecture table](architecture.md). Each VM has one default gateway through its corresponding pfSense interface. The host must not add a USER/DMZ bypass route.

Use pfSense as the internal NTP source. On each Ubuntu VM, merge its Chrony source example and inspect:

```bash
hostname
ip -br address
ip route
chronyc -n sources -v
chronyc tracking
```

Expected: the assigned subnet and one default route, a selected internal time source, and a normal synchronization state. On Windows, use `Get-NetIPConfiguration`, `w32tm /query /source`, and `w32tm /query /status`.


![DMZ configured NTP source and current synchronization](../screenshots/14-vm-configuration/A13-CFG-07__dmz-chrony-source-and-current-synchronization__349.png)

**Figure 349. DMZ configured NTP source and current synchronization.**

The selected source is the DMZ gateway and Chrony reports a normal state at the review time. This supports current readiness. It does not repair timestamps already recorded during an earlier clock error.

Use the [firewall policy](firewall-policy.md) to establish the ordered permits/denies and temporary enrollment path before installing Agents.

## 3. Install the DMZ Services

Install Nginx, Python, OpenSSH, dnsmasq, Suricata, and the matching Wazuh Agent. Create the low-privilege `a13web` service account and confirm that the Wazuh Agent has created its `wazuh` group. Then prepare the synthetic directories before installing the reference app:

```bash
sudo install -d /opt/a13
sudo install -d -o a13web -g a13web /var/lib/a13-web-lab /opt/a13/lab-data
sudo install -d -o a13web -g wazuh -m 2750 /var/log/a13
sudo install -m 644 src/dmz/web_lab.py /opt/a13/web_lab.py
sudo python3 -m py_compile /opt/a13/web_lab.py
```

Run these copy commands from a copy of this project on DMZ. Create `a13web` and confirm the `wazuh` group first. Install the service unit, merge Nginx and DNS examples, and validate with `nginx -t`, `dnsmasq --test`, and Suricata's configuration test before restarting services. Enable realtime FIM on `/opt/a13/lab-data`; prepare the separate SSH fixture path for `labuser`.

Create `testerA` and `testerB` with `htpasswd` interactively. Authenticate `/api/records/`, `/lab/cv-upload`, and `/lab/beacon`; Nginx must overwrite the actor header using `$remote_user`. Add request IDs to both Nginx and app audit. The backend remains loopback-only.

## 4. Install Collection and ELK on SOC

Install Wazuh Manager and the three matching Elastic components. Preserve the observed version set when reproducing this batch. Merge Manager JSON/archive settings, the pfSense rsyslog receiver, the custom rules, and both Logstash pipeline definitions.

Give Logstash read access through the appropriate group and directory permissions. Use persistent sincedb files. Archives feed the runner; they are not automatically an Elasticsearch input.

```bash
sudo /var/ossec/bin/wazuh-analysisd -t
sudo /var/ossec/bin/wazuh-logcollector -t
sudo rsyslogd -N1
sudo -u logstash /usr/share/logstash/bin/logstash --path.settings /etc/logstash --config.test_and_exit
systemctl is-active wazuh-manager elasticsearch logstash kibana
```

Expected: successful configuration checks and active core services. Native Wazuh Indexer/Dashboard/Filebeat are not required by this A13 route. Do not start a second indexer on the same ports merely to reproduce a GUI screenshot.


![SOC core services and agent-health review](../screenshots/00-environment/A13-ENV-10__soc-services-and-agent-health__017.png)

**Figure 017. SOC core services and agent-health review.**

This readiness snapshot checks the services and Agent connection state together. Service activity is a prerequisite for collection; the later scenario pages provide the separate evidence that particular test events reached the pipeline.

## 5. Configure Windows Telemetry

Install the Wazuh Agent and Sysmon inside VM2. Merge the [agent fragments](../configs/windows/ossec-agent-fragments.xml) and the focused [Sysmon configuration](../configs/windows/sysmon-a13.xml). Keep the physical host outside the monitored test scope.

Check `Get-Service WazuhSvc,Sysmon64`, then inspect Sysmon Event ID 1 and selected Event ID 3 records. On SOC, `sudo /var/ossec/bin/agent_control -l` must identify `A13_DMZ` and `A13_WIN`; a legacy enrollment is not a substitute for either.

## 6. Install and Check the Runner

On SOC, copy the recovered runner and wrapper to their documented paths, then run offline checks:

```bash
sudo install -d -m 750 /opt/a13/scenarios /opt/a13/evidence
sudo install -m 750 src/runner/a13_run.py /opt/a13/scenarios/a13_run.py
sudo install -m 750 src/runner/test_runner.py /opt/a13/scenarios/test_runner.py
sudo install -m 750 src/runner/a13-run /usr/local/sbin/a13-run
python3 src/runner/test_runner.py
```

Expected: 24 tests pass. These are logic tests, not 24 live attacks. The old `a13_engine.py` collect-only service is distinct from `a13-run`; do not enable a second response loop.

## 7. Validate One Event Before a Scenario

Generate one harmless HTTP request on Windows. Check app/Nginx audit on DMZ, the corresponding Manager archive record, and any alert expected by the chosen test. Confirm Kibana's data view and absolute time range. Then proceed to [baseline and run control](run-workflow.md).

For SSH, prove that `/var/log/auth.log` contains the intended failed and accepted events. Do not collect the same authentication stream a second time through journald and count both copies.

[Back to the project overview](../README.md).
