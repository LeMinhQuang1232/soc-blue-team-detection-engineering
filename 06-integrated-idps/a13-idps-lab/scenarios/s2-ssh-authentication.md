# S2 — SSH Authentication and Verified Impact

## Observation Profile

The `DEFAULT` firewall policy denies USER→DMZ SSH. For an authentication experiment, `OBSERVE_SSH` temporarily permits the controlled path so that DMZ `auth.log` can record failures and the prepared login. Firewall denies are not authentication failures.


![Default-deny control with no target authentication events](../screenshots/04-s2/A13-S2-01__default-deny-evaluation-and-no-auth__113.png)

**Figure 113. Default-deny control with no target authentication events.**

This auxiliary policy check confirms that the denied SSH path did not reach the authentication service. It is useful firewall evidence, but it cannot be reported as a completed brute-force detector test. It is outside the selected 18-run evaluation set.

## Failure-Burst Target

S2 counts canonical SSH failures from `/var/log/auth.log`. B0 requires at least five failures in 60 seconds. `S2_A1_RECOVERY2_20261126T035550Z` produced the selected TP; `S2_N_20261115T032104Z` produced TN. The slow multi-user variant `S2_E1_20261116T134904Z` produced FN.


![Selected S2 positive evaluation](../screenshots/04-s2/A13-S2-03__failed-auth-tp-evaluation__118.png)

**Figure 118. Selected S2 positive evaluation.**

The evaluation confirms the S2 target for this recovery run. Its 146.029-second saved latency includes the manually marked phase and collection/emission timing; it is not a measured password-cracking time.


![Failure count in the slow multi-user variant](../screenshots/04-s2/A13-S2-07__slow-multiuser-window-feature__134.png)

**Figure 134. Failure count in the slow multi-user variant.**

The selected slow variant stays below the failure threshold in the relevant window and is retained as FN. Counting failures across users is not a dedicated password-spraying model, and a separate multi-user TP screenshot does not replace this missed run.

## S2_CHAIN Is a Separate Target

The stronger chain requires failure evidence, an accepted `labuser` login, an impact event, and a DMZ FIM event with the same file path and nonempty SHA-256 within 120 seconds. The login uses a seeded lab credential; no password was discovered by cracking.

The selected test `S2_A2_20261115T061352Z` was FN for **S2_CHAIN**, even though S2 component activity existed. A later development run, `S2_A2_20261115T091715Z`, demonstrates the intended join. Its successful chain result is auxiliary development evidence, not a replacement test outcome.


![Selected S2_CHAIN test remains a false negative](../screenshots/04-s2/A13-S2-05__chain-test-fn-evaluation__125.png)

**Figure 125. Selected S2_CHAIN test remains a false negative.**

The saved evaluation names S2_CHAIN as the target and records no completed target incident. Authentication/impact observations alone cannot override that result. Keeping this screenshot beside the successful development evidence prevents the two runs from being merged into one account.


![Impact and FIM in the later development run](../screenshots/04-s2/A13-S2-04__chain-development-impact-and-fim__122.png)

**Figure 122. Impact and FIM in the later development run.**

The path/hash correspondence demonstrates how the intended chain can corroborate a service-side change. FIM alone does not identify the remote source or SSH account; that attribution comes from the companion authentication and impact records.

After an SSH response test, verify recovery while the observation profile is still in effect, then restore `DEFAULT`. A failed connection after returning to default deny cannot establish failed rollback.

[All S2 screenshots](../screenshots/04-s2/README.md) · [Evaluation groups](../evaluation/README.md)
