# pfSense Containment, Verification, and Recovery

A13 uses pfSense to temporarily block traffic from a selected source IP to the DMZ. The SOC controller requests the block while the firewall enforces it. Suricata provides passive IDS observations that support detection and investigation.

## Policy Gate

Automatic containment must be explicitly enabled for the run. Before taking action, the controller checks that the incident matches the run's focus uses the required policy profile, falls within the permitted source and target scope and includes supporting evidence IDs.

S2 response requires `OBSERVE_SSH` while S6 requires `CHAIN_OBSERVE`. Under `CHAIN_OBSERVE`, the individual stages remain observational so that the campaign can progress to the complete S6 incident before containment begins.

On the USER interface, `A13_BLOCK_TO_DMZ` blocks traffic from addresses in `A13_AUTO_BLOCK` to the DMZ. This rule sits above the rules that permit USER-to-DMZ services. Telemetry collection to SOC and authorized administration remain available through their separate access paths.

The runner supports only 3 firewall operations: `status`, `add 192.168.10.10 TTL` and `del 192.168.10.10`. Automated containment is therefore limited to the Windows lab source. The helper provided in the deployment guide accepts a wider, validated USER address range, its address restrictions should not be confused with the runner's fixed-source limit.

See the [ordered firewall policy](firewall-policy.md) for aliases, rule placement and helper prerequisites.

## Verifying Containment

A successful response must be checked at 3 levels:

| Check | Evidence to collect |
|---|---|
| Table update | The intended source IP appears in `A13_AUTO_BLOCK`. |
| Firewall rule match | Firewall logs identify the block rule or a corresponding rule-counter increase is tied to the test traffic. |
| Client impact | A fresh connection to a previously permitted service fails while containment is active. |

The controller saves the intended action in the run state before sending the SSH command. If the request times out or its result is unclear, it does not automatically repeat the action or extend the block.

A response status of `table_present` confirms that the address appears in the table. Client tests and matching PF observations are still needed to confirm that the firewall blocked the intended traffic.

<p align="center">
  <img src="../screenshots/09-response/A13-RSP-01__before-blocked-recovered-verification__245.png" alt="S6 verification checkpoints before, during, and after containment">
</p>

<p align="center"><strong>Figure 245. S6 verification checkpoints before, during, and after containment.</strong></p>

The records mark the operator's before, blocked and recovered checkpoints for the selected S6 response run. They establish the sequence used to compare the firewall observations with the client tests. The checkpoint labels alone do not demonstrate uninterrupted blocking between observations.

<p align="center">
  <img src="../screenshots/09-response/A13-RSP-03__client-before-blocked-recovered-a__251.png" alt="Client HTTP access before containment, during blocking, and after recovery">
</p>

<p align="center"><strong>Figure 251. Client HTTP access before containment, during blocking, and after recovery.</strong></p>

The client requests succeed before containment, time out during the recorded block period and succeed again after recovery. These results show the effect on client access at the sampled times. They should be matched with PF evidence from the same source, destination, service and run interval to distinguish firewall containment from an application or service failure.

## Connection States and TTL

pfSense maintains connection states so adding an address to the block table may leave an existing connection usable. The lab helper removes states between the selected source, the DMZ target and verification uses fresh connections. See the [Netgate firewall troubleshooting guidance](https://docs.netgate.com/pfsense/en/latest/troubleshooting/firewall.html).

The configured time to live (`TTL`) defines the intended block duration. The helper maintains expiry records and reconciles them with the PF table. Verification records the planned expiry, the last check that found the address present and the first check that found it absent.

For the selected S6 response run on **November 25, 2026**, the recorded times were:

| Observation | Time (UTC) |
|---|---|
| Last confirmed table presence | `14:28:36.059536Z` |
| Planned expiry | `14:28:36.272971Z` |
| First confirmed absence and recovered checkpoint | `14:30:28.857799Z` |

The removal occurred between the last presence check and the first absence check. Because it was not observed directly, the interval does not establish an exact deletion time or demonstrate that the TTL was exceeded.

For DNS verification, use a new query name and a fresh UDP socket so cached answers or existing states do not obscure the result. For HTTP, distinguish a connection failure from an application rejection such as an authorization error.

<p align="center">
  <img src="../screenshots/09-response/A13-RSP-05__historical-containment-local-health-and-both-agent-receipts__351.webp" alt="Historical DMZ health check and Agent records during S6 containment">
</p>

<p align="center"><strong>Figure 351. Historical DMZ health check and Agent records during S6 containment.</strong></p>

The archive review found 5 `A13_WIN` records and 17 `A13_DMZ` records within the selected Manager-receipt interval. It also found a DMZ-local request from `127.0.0.1` to `GET /health` that returned `200`.

These observations show that telemetry reached the Manager at recorded points during containment and that the application answered a local health check. They support the intended separation between blocking Windows-to-DMZ access and preserving local service operation and SOC telemetry. They do not establish continuous Agent connectivity throughout the entire interval.

## Two Users Sharing One Source IP

The separate S5 response demonstration uses 2 local Windows accounts on `192.168.10.10`. Because containment matches the source IP, both accounts lose access to the affected DMZ services when that address is blocked. The rule cannot isolate only the uploader or beaconing account.

A local DMZ health check can still succeed because it does not follow the blocked Windows-to-DMZ path.

## Rollback and Recovery

Rollback removes the entry associated with the run and records the result in the audit trail. Confirm that the address is absent from the table then test a fresh connection to a service permitted by the active policy profile.

Verify recovery under the profile that originally allowed the service before restoring `DEFAULT`. Otherwise, the intended SSH deny in `DEFAULT` could be mistaken for a failed rollback.

If the source is already blocked before a run begins, identify the owning run or operator action before making changes. Do not silently extend or remove an existing block.

[Back to the project overview](../README.md).
