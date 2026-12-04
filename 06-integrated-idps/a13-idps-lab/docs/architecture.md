# Architecture and Traffic Flow

A13 uses 4 virtual machines to separate the firewall, Windows endpoint, DMZ services and SOC analysis. The DMZ VM hosts the application and sensors while the SOC VM collects logs, runs detection - correlation and controls temporary firewall containment.

The physical Windows host manages the VMs and provides administrative access. It is outside the four-VM lab.

## Nodes and Networks

| Node | Lab address and gateway | Role |
|---|---|---|
| pfSense VM1 | USER: `192.168.10.1`, DMZ: `192.168.20.1`, SOC: `192.168.30.1` | Routes traffic between zones, applies firewall policy, generates firewall logs and enforces containment |
| Windows VM2 | `192.168.10.10/24`, gateway: `192.168.10.1` | Generates controlled HTTP, DNS and SSH traffic, runs the Wazuh Agent and Sysmon |
| Ubuntu DMZ VM3 | `192.168.20.10/24`, gateway: `192.168.20.1` | Runs Nginx, the web application, SSH, DNS, Suricata and the Wazuh Agent |
| Ubuntu SOC VM4 | `192.168.30.10/24`, gateway: `192.168.30.1` | Runs Wazuh Manager, the Python runner, Logstash, Elasticsearch and Kibana |
| Administration host | `192.168.30.20/24`, no default gateway on the Host-Only adapter | Runs VirtualBox and provides SSH administration and tunneled Kibana access |

`A13_USER` and `A13_DMZ` are separate VirtualBox Internal Networks. Traffic between these networks and SOC passes through pfSense and follows the configured firewall policy.

`A13_SOC` is a Host-Only network shared by the SOC VM, the pfSense SOC interface and the administration host. The host can therefore reach SOC directly for administration without routing that connection through pfSense.

pfSense also has a NAT/WAN adapter for controlled installation and update access. Scenario traffic uses the internal lab addresses.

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

    HOST <-->|"Host-Only: SSH administration and Kibana tunnel"| SOC
```

<p align="center">
  <img src="../screenshots/00-environment/A13-ENV-06__pfsense-zone-interfaces__011.png" alt="pfSense interface assignments for the USER, DMZ, and SOC networks">
</p>

<p align="center"><strong>Figure 011. pfSense interface assignments for the USER, DMZ and SOC networks.</strong></p>

The interface assignments place USER, DMZ and SOC on separate subnets with pfSense acting as their gateway. This creates the boundary used to control client access to DMZ services. Traffic dropped on the USER interface before forwarding does not reach the DMZ sensor so firewall logs and DMZ observations provide visibility at different points along the path.

## Three Traffic Paths

The lab separates scenario traffic, telemetry collection and response commands so that containment can block access to DMZ services while preserving monitoring and administration.

| Path | Route | Purpose |
|---|---|---|
| Scenario traffic | Windows → pfSense → DMZ | Sends controlled requests and observes firewall decisions and application behavior |
| Telemetry collection | Windows and DMZ Agents → SOC over TCP `1514`, pfSense → SOC over UDP `514` | Collects endpoint, service and firewall events |
| Response control | SOC → restricted SSH helper on pfSense | Adds or removes temporary source-IP blocks and checks firewall status |

Containment applies to the selected source's traffic toward the DMZ. Agent-to-SOC collection remains governed by separate rules and the administration host retains its direct Host-Only connection to SOC.

A local DMZ request to `/health` follows another path: it checks the application from within the DMZ VM. A successful local health check can confirm that the service is responding but it does not demonstrate that Windows can reach it through the firewall.

<p align="center">
  <img src="../screenshots/00-environment/A13-ENV-03__windows-os-and-network__007.png" alt="Windows Server endpoint operating system and USER network configuration">
</p>

<p align="center"><strong>Figure 007. Windows Server endpoint operating system and USER network configuration.</strong></p>

The recorded endpoint runs Windows Server 2022 on the USER network at `192.168.10.10`. This VM generates the scenario traffic and supplies endpoint telemetry through the Wazuh Agent and Sysmon. It is separate from the physical Windows host used to administer the lab.

## Service Placement and Versions

The recorded environment used Wazuh `4.14.8`, Elasticsearch, Logstash - Kibana `8.19.24` and Suricata `7.0.3`.

On SOC, Elasticsearch listens on `127.0.0.1:9200` and Kibana on `127.0.0.1:5601`. The administration host accesses Kibana through an SSH tunnel.

On DMZ, the web application listens on `127.0.0.1:8080`. Nginx exposes the HTTP service at `192.168.20.10:80` and forwards requests to the application. This keeps the backend accessible through the proxy rather than exposing its listening port directly to the other lab networks.

## Resource Requirements and Sensor Visibility

The lab runs with limited host memory and storage. Before a scenario begins, readiness checks cover service status, available disk space, clock synchronization, packet capture and the arrival of test events at SOC. Storing the DMZ virtual disk on USB changes its storage location, the running VM still consumes host RAM.

Each source contributes a different part of the investigation:

- **Suricata** observes traffic reaching the DMZ network adapter. It cannot report requests that pfSense drops before they reach DMZ.
- **Application audit logs** record application actions and authorization outcomes, providing the context needed to assess record-level behavior behind Nginx.
- **Sysmon** provides process and connection context from the Windows endpoint. Its visibility is limited to that endpoint.

These sources are combined during analysis to relate client activity, firewall decisions, application effects and endpoint behavior.

[Back to the project overview](../README.md).
