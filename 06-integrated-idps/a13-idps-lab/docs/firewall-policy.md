# Firewall Policy and Response Boundary

The following tables describe the intended IPv4 rule order from the supplied four-VM installation guide and should be checked against both the pfSense GUI and the active `pfctl` state before each new run. They document the policy rather than provide an exported pfSense configuration and logging should remain enabled on the experiment rules so that test traffic can be traced during analysis.

## Aliases

| Alias | Value | Purpose |
| :--- | :--- | :--- |
| `A13_AUTO_BLOCK` | Sentinel `192.0.2.254` and temporary lab source entries | Keeps the PF table present while allowing selected lab sources to be added for containment |
| `A13_PRIVATE` | RFC1918 ranges `10.0.0.0/8`, `172.16.0.0/12` and `192.168.0.0/16` | Excludes private destinations from temporary external update access |
| `A13_WEB` | TCP ports 80 and 443 | Defines the permitted web service ports |
| `A13_ENROLL` | TCP 1514 with TCP 1515 temporarily included during enrollment | Supports Agent communication and initial registration |

The sentinel keeps the block table populated without initially blocking a lab node as `192.0.2.254` is not assigned to any VM. Once Agent registration is complete, remove port 1515 from `A13_ENROLL` and close the corresponding enrollment access on the Manager’s host firewall while retaining port 1514 for Agent communication.

## USER Interface Rule Order

Apply the USER rules in the order shown below so that containment and private-network restrictions take effect before the service and update permissions.

| Order | Action and protocol | Source → destination | Port and purpose |
| ---: | :--- | :--- | :--- |
| 1 | Block any | `A13_AUTO_BLOCK` → DMZ net | All ports, placing containment before service permits |
| 2 | Pass TCP | WIN `.10.10` → SOC `.30.10` | `A13_ENROLL` for Agent communication and temporary registration |
| 3 | Block any | USER net → SOC net | Denies all other USER-to-SOC access |
| 4 | Pass TCP, normally disabled | WIN `.10.10` → DMZ `.20.10` | Port 22 for the controlled `OBSERVE_SSH` exception |
| 5 | Block TCP | USER net → DMZ `.20.10` | Port 22, enforcing the default SSH restriction |
| 6 | Pass TCP | USER net → DMZ `.20.10` | `A13_WEB` for permitted web services |
| 7 | Pass TCP/UDP | USER net → DMZ `.20.10` | Port 53 for lab DNS |
| 8 | Block any | USER net → DMZ net | Denies remaining USER-to-DMZ traffic |
| 9 | Pass TCP/UDP | USER net → USER gateway | Port 53 for the firewall resolver |
| 10 | Pass UDP | USER net → USER gateway | Port 123 for internal NTP |
| 11 | Pass TCP, installation only | USER net → **not** `A13_PRIVATE` | `A13_WEB` for temporary external updates |
| 12 | Block any | USER net → any | Denies all remaining traffic |

Both `OBSERVE_SSH` and `CHAIN_OBSERVE` require the controlled SSH permit to be enabled above the default SSH deny. `CHAIN_OBSERVE` also applies a runner policy that prevents an early component response from interrupting the chain scenario.

Keep this exception limited to the designated Windows source, DMZ SSH service and preserve the private-network denies above the temporary update permit. A general USER allow-any rule would bypass the intended restrictions and change the conditions under which the scenarios are evaluated.

## DMZ and SOC Interface Policies

On the DMZ interface, allow the DMZ Agent to communicate with SOC before denying other DMZ-to-SOC traffic then permit gateway DNS, gateway NTP and temporary external web updates before the final deny. This policy does not grant broad access to initiate connections toward Windows although responses to an already permitted connection can pass through the firewall’s existing state.

On the SOC interface, allow the administration host to reach pfSense over HTTPS and the SOC runner to reach pfSense over SSH followed by gateway DNS, gateway NTP, temporary external web updates and a final deny. Connections from the physical host to the SOC VM travel directly across the Host-Only network so access to the VM must also be restricted by the SOC host firewall.

## Restricted Helper Setup

Install the reviewed helper on pfSense at `/root/a13-pf.sh` with root ownership and mode `700`, and keep the SOC private key at `/root/.ssh/a13_pf` on the SOC VM. Neither the private key nor a complete `authorized_keys` export should be published with the project.

Configure the corresponding pfSense `authorized_keys` entry to force execution of the helper and disable port forwarding, agent forwarding, X11 forwarding and PTY allocation. Before enabling strict host-key checking, verify and pin the expected pfSense SSH host key.

The helper uses `lockf` to coordinate operations, stores root-only response metadata under `/conf/a13-response` and manages temporary entries in `A13_AUTO_BLOCK`. Add its `--reconcile` command through the local cron mechanism described in the installation guide then verify the table contents, expiry metadata and firewall rule order before enabling automated response.

Reconciliation forms part of the TTL cleanup mechanism so its operation must be considered when interpreting an entry’s expiry. It does not independently guarantee continuous service availability.

## Inspect and Roll Back Containment

On SOC, use the following sequence to inspect the PF table, remove the fixed lab source through rollback and check the resulting state:

```bash
sudo a13-run pf status
sudo a13-run pf rollback
sudo a13-run pf status
```

Before issuing rollback, preserve the response evidence and confirm which run owns the temporary entry. After removal, verify a fresh connection under the appropriate observation profile and restore the default policy once verification is complete.

The [containment analysis](active-response.md) explains how PF table membership, traffic matched by the blocking rule and client connection failure provide separate evidence for evaluating the response.

[Deployment](deployment.md) · [Architecture](architecture.md) · [Project overview](../README.md)
