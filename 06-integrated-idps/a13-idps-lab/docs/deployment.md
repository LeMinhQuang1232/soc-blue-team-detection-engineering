# Four-VM Deployment and Readiness

This guide describes the deployment sequence for the four-VM A13 lab. It follows the supplied installation guide and the configurations shown in the review screenshots.

The files in [configs](../configs/README.md) provide examples to merge into the existing configuration. Review each example before applying it as these files are not complete replacements for system configuration files.

## 1. Create the Network Attachments

Create `A13_USER` and `A13_DMZ` as VirtualBox Internal Networks then create `A13_SOC` as a Host-Only network. Assign `192.168.30.20/24` to the physical host’s SOC adapter and leave its default gateway empty. Disable the VirtualBox DHCP service for `A13_SOC`.

Attach 4 adapters to pfSense: NAT/WAN, USER, DMZ and SOC. Each remaining VM uses 1 adapter connected to its assigned network:

- Windows connects to USER.
- Ubuntu DMZ connects to DMZ.
- Ubuntu SOC connects to SOC.

When assigning pfSense interfaces match them to the adapter MAC addresses. Do not assume that a particular network will always use the same `emX` interface name.

The lab uses Windows Server 2022 for the Windows endpoint and Ubuntu 24.04 LTS for the DMZ VM as confirmed by the configuration review. Allocate VM resources within the physical host’s capacity and keep an independent backup of any VDI stored on a USB drive.

## 2. Establish Routing, Time and Access

Assign the addresses listed in the [architecture table](architecture.md). Each VM should have 1 default route through its corresponding pfSense interface. Keep USER and DMZ traffic on this routed path by avoiding bypass routes through the physical host.

Configure pfSense as the internal NTP source. On each Ubuntu VM, merge the appropriate Chrony source example then inspect the network and time settings:

```bash
hostname
ip -br address
ip route
chronyc -n sources -v
chronyc tracking
```

The output should show the assigned subnet, 1 default route, a selected internal time source and a normal synchronization state.

On Windows, inspect the equivalent settings with:

```powershell
Get-NetIPConfiguration
w32tm /query /source
w32tm /query /status
```

<p align="center">
  <img src="../screenshots/14-vm-configuration/A13-CFG-07__dmz-chrony-source-and-current-synchronization__349.png" alt="DMZ configured NTP source and current synchronization">
</p>

<p align="center">
  <strong>Figure 349. DMZ configured NTP source and current synchronization.</strong>
</p>

The screenshot confirms that Chrony was synchronized with the DMZ gateway at the time of review although timestamps recorded before synchronization may still reflect the earlier clock error.

Before installing the Wazuh Agents, configure the permit and deny rules in the order specified by the [firewall policy](firewall-policy.md) including the temporary access needed for Agent enrollment.

## 3. Install the DMZ Services

Install Nginx, Python, OpenSSH, dnsmasq, Suricata and the matching Wazuh Agent. Create the low-privilege `a13web` service account and confirm that Agent installation has created the `wazuh` group.

From a local copy of this project on the DMZ VM, prepare the application directories and install the reference app:

```bash
sudo install -d /opt/a13
sudo install -d -o a13web -g a13web /var/lib/a13-web-lab /opt/a13/lab-data
sudo install -d -o a13web -g wazuh -m 2750 /var/log/a13
sudo install -m 644 src/dmz/web_lab.py /opt/a13/web_lab.py
sudo python3 -m py_compile /opt/a13/web_lab.py
```

Install the application service unit then merge the Nginx and DNS configuration examples. Run `nginx -t`, `dnsmasq --test` and Suricata’s configuration test before restarting the services.

Enable realtime FIM for `/opt/a13/lab-data` and prepare the separate SSH fixture path used by `labuser`.

Create the `testerA` and `testerB` credentials interactively with `htpasswd`. Require authentication for `/api/records/`, `/lab/cv-upload` and `/lab/beacon`. Configure Nginx to overwrite the actor header with `$remote_user` so that the application receives the authenticated identity.

Include request IDs in both the Nginx logs and application audit records. Keep the application backend bound to loopback.

## 4. Install Collection and ELK on SOC

Install Wazuh Manager, Elasticsearch, Logstash and Kibana on the SOC VM. When reproducing this batch, retain the version set recorded in the lab evidence.

Merge the Manager JSON and archive settings, the pfSense rsyslog receiver, the custom Wazuh rules and both Logstash pipeline definitions. Give Logstash the required read access through the appropriate groups, directory permissions and configure persistent sincedb files.

The Manager archives supply events to the Python runner. They do not become an Elasticsearch input automatically.

Validate the configuration and check the core services:

```bash
sudo /var/ossec/bin/wazuh-analysisd -t
sudo /var/ossec/bin/wazuh-logcollector -t
sudo rsyslogd -N1
sudo -u logstash /usr/share/logstash/bin/logstash --path.settings /etc/logstash --config.test_and_exit
systemctl is-active wazuh-manager elasticsearch logstash kibana
```

The configuration checks should complete successfully and all 4 core services should report `active`.

This A13 ingestion route does not require native Wazuh Indexer, Wazuh Dashboard or Filebeat. Avoid starting a second indexer on the same ports solely to reproduce a GUI screenshot.

<p align="center">
  <img src="../screenshots/00-environment/A13-ENV-10__soc-services-and-agent-health__017.png" alt="SOC core services and agent-health review">
</p>

<p align="center">
  <strong>Figure 017. SOC core services and agent-health review.</strong>
</p>

This snapshot records the service status and Agent connection state together. Active services establish collection readiness. The scenario evidence later confirms whether the specific test events reached the pipeline.

## 5. Configure Windows Telemetry

Install the Wazuh Agent and Sysmon inside Windows VM2. Merge the [Agent configuration fragments](../configs/windows/ossec-agent-fragments.xml) and the focused [Sysmon configuration](../configs/windows/sysmon-a13.xml). Keep the physical host outside the monitored test scope.

Check the Windows services:

```powershell
Get-Service WazuhSvc,Sysmon64
```

Then inspect Sysmon Event ID 1 and the selected Event ID 3 records to confirm that the expected telemetry is available.

On SOC, check Agent enrollment and connectivity:

```bash
sudo /var/ossec/bin/agent_control -l
```

The list must identify `A13_DMZ` and `A13_WIN`. A legacy enrollment does not substitute for either of these lab Agents.

## 6. Install and Check the Runner

From a local copy of this project on SOC, install the recovered runner, its test file and the command wrapper:

```bash
sudo install -d -m 750 /opt/a13/scenarios /opt/a13/evidence
sudo install -m 750 src/runner/a13_run.py /opt/a13/scenarios/a13_run.py
sudo install -m 750 src/runner/test_runner.py /opt/a13/scenarios/test_runner.py
sudo install -m 750 src/runner/a13-run /usr/local/sbin/a13-run
python3 src/runner/test_runner.py
```

The expected result is **24 passing logic tests**. These checks validate runner logic and do not represent 24 live attacks.

The older `a13_engine.py` collect-only service is separate from `a13-run`. Keep their roles distinct and avoid enabling a second response loop.

## 7. Validate One Event Before a Scenario

Generate 1 harmless HTTP request from Windows. Follow that request through the application and Nginx audit records on DMZ then locate the corresponding record in the Wazuh Manager archive. If the chosen test is expected to generate an alert, verify that alert as well.

In Kibana, select the appropriate data view and an absolute time range that includes the request. Once the event path is verified, continue to [baseline and run control](run-workflow.md).

For SSH tests, confirm that `/var/log/auth.log` contains the intended failed and accepted authentication events. Avoid collecting the same authentication stream again through journald and counting the duplicate records as separate events.

[← Back to the project overview](../README.md)
