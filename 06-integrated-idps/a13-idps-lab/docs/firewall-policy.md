# Firewall Policy and Response Boundary

These rule tables are transcribed from the supplied four-VM guide. They describe the intended ordered IPv4 policy, not an exported pfSense configuration. Compare the GUI and `pfctl` state before a new run. Keep logging enabled on the experiment rules.

## Aliases

| Alias | Value | Use |
|---|---|---|
| `A13_AUTO_BLOCK` | Sentinel `192.0.2.254`; temporary lab source entries | Keeps the PF table present without initially blocking a lab node |
| `A13_PRIVATE` | RFC1918 ranges: `10/8`, `172.16/12`, `192.168/16` | Exclusion for temporary external update access |
| `A13_WEB` | TCP 80, 443 | Permitted web traffic |
| `A13_ENROLL` | TCP 1514; temporary 1515 during enrollment | Agent transport and registration |

The sentinel is not a VM address. Remove 1515 from the enrollment alias and Manager/host firewall once registration is complete; 1514 remains available for Agent traffic.

## USER Interface Order

| Order | Action / protocol | Source → destination | Port / purpose |
|---:|---|---|---|
| 1 | Block any | `A13_AUTO_BLOCK` → DMZ net | Any; containment before service permits |
| 2 | Pass TCP | WIN `.10.10` → SOC `.30.10` | `A13_ENROLL` |
| 3 | Block any | USER net → SOC net | Other access denied |
| 4 | Pass TCP, normally disabled | WIN `.10.10` → DMZ `.20.10` | 22; `OBSERVE_SSH` |
| 5 | Block TCP | USER net → DMZ `.20.10` | 22; default SSH deny |
| 6 | Pass TCP | USER net → DMZ `.20.10` | `A13_WEB` |
| 7 | Pass TCP/UDP | USER net → DMZ `.20.10` | 53; lab DNS |
| 8 | Block any | USER net → DMZ net | Remaining DMZ traffic |
| 9 | Pass TCP/UDP | USER net → USER gateway | 53; firewall resolver |
| 10 | Pass UDP | USER net → USER gateway | 123; internal NTP |
| 11 | Pass TCP, installation only | USER net → **not** `A13_PRIVATE` | `A13_WEB`; temporary updates |
| 12 | Block any | USER net → any | Remaining traffic |

`OBSERVE_SSH` and `CHAIN_OBSERVE` require the controlled SSH exception above the default deny. The latter is also a runner policy preventing early component response. Do not add a general USER allow-any rule or move update permits above private-network denies.

## DMZ and SOC Interfaces

DMZ permits its Agent to SOC, then denies other DMZ→SOC traffic. It permits gateway DNS/NTP and temporary external web updates, then denies the rest. It has no broad permission to initiate sessions to Windows. Stateful return traffic is distinct from a new permitted DMZ→USER session.

SOC permits the administration host to pfSense HTTPS and the SOC runner to pfSense SSH, followed by gateway DNS/NTP, temporary external web updates and a final deny. HOST→SOC VM access remains directly on Host-Only and is restricted by SOC's host firewall.

## Restricted Helper Setup

Install the reviewed helper at `/root/a13-pf.sh` on pfSense with root ownership and mode 700. The SOC private key stays local at `/root/.ssh/a13_pf`; publish neither it nor a full authorized_keys export. The corresponding firewall key entry must force this helper and disable port forwarding, agent forwarding, X11 forwarding and PTY. Pin the expected firewall host key before using strict host-key checking.

The helper uses `lockf`, root-only metadata in `/conf/a13-response`, and the `A13_AUTO_BLOCK` table. Add its `--reconcile` command to the local cron mechanism described by the guide. Validate table state, expiry metadata and rule order before enabling response. Reconciliation is part of the TTL mechanism, not an independent continuous-availability guarantee.

On SOC, inspect and recover the fixed lab source with:

```bash
sudo a13-run pf status
sudo a13-run pf rollback
sudo a13-run pf status
```

Use rollback after preserving response evidence and confirming which run owns the entry. Verify a fresh connection under its observation profile, then restore default policy. [Containment analysis](active-response.md) explains why membership, matched PF traffic and client failure are separate checks.

[Deployment](deployment.md) · [Architecture](architecture.md) · [Project overview](../README.md)
