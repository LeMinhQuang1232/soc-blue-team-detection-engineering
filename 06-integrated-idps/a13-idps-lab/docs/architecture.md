# Architecture and Traffic Planes

A13 separates service execution from collection and analysis. VM3 runs the DMZ application and sensors. VM4 runs Wazuh Manager, the Python runner, Logstash, Elasticsearch, and Kibana. The Windows physical host only administers the VMs.

## Nodes and Networks

| Node | Address and gateway | Role |
|---|---|---|
| pfSense | USER `.10.1`, DMZ `.20.1`, SOC `.30.1` | Routing, policy, filterlog, and PF enforcement |
| Windows VM2 | `192.168.10.10/24`, gateway `.10.1` | Controlled HTTP/DNS/SSH traffic, Wazuh Agent, and Sysmon |
| Ubuntu DMZ VM3 | `192.168.20.10/24`, gateway `.20.1` | Nginx, loopback web app, SSH, DNS, Suricata, and Wazuh Agent |
| Ubuntu SOC VM4 | `192.168.30.10/24`, gateway `.30.1` | Collection, detection, correlation, response, and ELK |
| Administration host | `192.168.30.20/24`, no gateway on Host-Only adapter | VirtualBox and SSH/Kibana access |

`A13_USER` and `A13_DMZ` are separate VirtualBox Internal Networks. `A13_SOC` is Host-Only. The NAT/WAN adapter belongs to pfSense and is used for controlled installation/update access, not experiment destinations.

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


![pfSense zone interface assignments](../screenshots/00-environment/A13-ENV-06__pfsense-zone-interfaces__011.png)

**Figure 011. pfSense zone interface assignments.**

The firewall assigns separate USER, DMZ, and SOC subnets. These interfaces establish the routed boundary used by the experiments. A packet rejected on USER does not subsequently appear at the DMZ sensor, so firewall and DMZ evidence answer different questions.

## Three Traffic Planes

| Plane | Path | What it establishes |
|---|---|---|
| Data | Windows → pfSense → DMZ | Controlled requests, firewall permits/denies, and application effects |
| Monitoring | Agents → SOC over TCP 1514; pfSense → SOC syslog UDP 514 | Endpoint, service, and firewall observations |
| Control | SOC → restricted SSH helper on pfSense | Temporary USER→DMZ source containment and rollback |

Containment targets the source's access to DMZ. It must not remove the separate Agent→SOC or administration paths. Local `/health` checks on DMZ also use a different path from Windows-originated HTTP requests.


![Windows operating system and endpoint network](../screenshots/00-environment/A13-ENV-03__windows-os-and-network__007.png)

**Figure 007. Windows operating system and endpoint network.**

The observed endpoint runs Windows Server 2022 at the USER address. The installation guide also describes a Windows 11 guest option, but the recorded experiments are attributed to the displayed Server endpoint. The physical Windows host remains an administration device.

## Service Placement and Versions

The reviewed service snapshots show Wazuh `4.14.8`, Elasticsearch/Kibana/Logstash `8.19.24`, and Suricata `7.0.3`. These values describe the evidence set; they are not instructions to install whichever version a current vendor page now recommends.

Elasticsearch and Kibana bind to loopback on SOC (`9200` and `5601`). The host opens Kibana through an SSH tunnel. The app binds to DMZ loopback (`127.0.0.1:8080`) behind Nginx on `192.168.20.10:80`.

## Resource and Visibility Limits

The lab was run under tight memory and storage constraints. Moving the DMZ VDI to USB changes storage placement, not the host RAM requirement. Readiness is based on service health, free space, clocks, capture statistics, and actual ingest rather than an assumption that all services fit comfortably.

Suricata sees traffic reaching the DMZ NIC. Application audit is needed for record-level effects behind the proxy. Sysmon adds endpoint process context; it is not a network-wide sensor.

The supplied draw.io was used as a topology reference. The Mermaid diagrams here use the implemented S5 upload-plus-beacon contract and the two actual Logstash routes, rather than older simplified labels in that drawing.

[Back to the project overview](../README.md).
