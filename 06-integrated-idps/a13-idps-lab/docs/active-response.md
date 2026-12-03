# pfSense Containment, Verification, and Recovery

A13's controller applies source-IP containment on pfSense. Suricata supplies passive IDS observations; it is not the inline enforcement component.

## Policy Gate

A response requires an enabled run, the incident matching that run's focus, the expected profile, source/target scope, and evidence IDs. `S2` response requires `OBSERVE_SSH`; `S6` requires `CHAIN_OBSERVE`. In the latter profile, component incidents remain observational until S6 is complete.

The USER rule `A13_BLOCK_TO_DMZ` uses table `A13_AUTO_BLOCK` before the permitted USER→DMZ rules. Keep USER/DMZ→SOC collection and host administration allowed separately.

The runner sends only `status`, `add 192.168.10.10 TTL`, or `del 192.168.10.10`. The guide-derived PF helper permits a wider bounded USER range, so the runner's fixed-source restriction is an additional boundary, not a property of every helper caller.

Read the [ordered firewall policy](firewall-policy.md) for aliases, rule placement and helper prerequisites.

## Three Separate Claims

| Claim | Required observation |
|---|---|
| The command updated the table | The exact source appears in PF status |
| The block rule matched test traffic | Matching PF log/tracker/counter evidence |
| Access was actually contained | A fresh previously permitted client connection fails |

The controller stores intent before SSH and does not automatically retry or extend a state after an ambiguous outcome. `table_present` proves membership only. The helper handles TTL records and reconciliation; verification still has to establish the network effect.


![S6 before, blocked, and recovered verification records](../screenshots/09-response/A13-RSP-01__before-blocked-recovered-verification__245.png)

**Figure 245. S6 before, blocked, and recovered verification records.**

These records preserve the operator checkpoints of the selected S6 response run. They must be read with the client and PF observations, because an operator note and a planned expiry do not independently establish continuous blocking or an exact deletion time.


![Client connectivity across S6 containment and recovery](../screenshots/09-response/A13-RSP-03__client-before-blocked-recovered-a__251.png)

**Figure 251. Client connectivity across S6 containment and recovery.**

The client observations distinguish successful access before containment, failures during the recorded block period, and later recovery. The requests are new connections; an already open state is not a valid substitute. Matching source, service, and run timing are required when joining this image to PF evidence.

## State and TTL

pfSense is stateful: a newly changed block rule may not terminate an existing state. The lab helper removes states for the chosen source-to-DMZ target, and verification opens a new connection. See the [Netgate state-table guidance](https://docs.netgate.com/pfsense/en/latest/troubleshooting/firewall.html).

Record the configured TTL, last observed table presence, and first observed absence separately. In S6, the planned expiry was `14:28:36.272971Z`, last presence `14:28:36.059536Z`, and first absent/recovered checkpoint `14:30:28.857799Z` on November 25. That observation gap bounds deletion; it is not a measured 112.8-second TTL overrun.

Use a new DNS name and UDP socket for DNS verification, and distinguish application rejection from a firewall drop. Recover access under the profile that originally permitted the service, then restore `DEFAULT` and its intended SSH deny.


![Historical local health and Agent receipts during the S6 block window](../screenshots/09-response/A13-RSP-05__historical-containment-local-health-and-both-agent-receipts__351.webp)

**Figure 351. Historical local health and Agent receipts during the S6 block window.**

The archive review found five A13_WIN and seventeen A13_DMZ records in the Manager-receipt interval. It also found a local 127.0.0.1 GET /health returning 200 on DMZ. These are observations at recorded times, not proof that both Agents stayed continuously Active throughout every second of containment.

## Two Users on One Source

The S5 response demonstration blocks both Windows local users because both use `192.168.10.10`. PF cannot isolate only the uploader or beaconer with this IP-based rule. A local DMZ health check can remain successful while HTTP from that Windows source is blocked.

Rollback must remove the run's entry, preserve an audit trail, and verify fresh permitted access. If a source is already blocked before the run, investigate its owner/run rather than extending it silently.

[Back to the project overview](../README.md).
