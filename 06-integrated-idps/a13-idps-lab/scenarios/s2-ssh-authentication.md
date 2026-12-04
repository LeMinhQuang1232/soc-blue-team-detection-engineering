# S2 — SSH Authentication and Verified Impact

## Observation Profile

The `DEFAULT` firewall policy blocks SSH from USER to DMZ while `OBSERVE_SSH` temporarily permits the controlled connection so that `/var/log/auth.log` on DMZ can record failed attempts and the prepared login. Traffic blocked before reaching the SSH service must be treated as firewall evidence rather than counted as authentication failures.

<p align="center">
  <img src="../screenshots/04-s2/A13-S2-01__default-deny-evaluation-and-no-auth__113.png" alt="Default-deny policy check showing no target SSH authentication events">
</p>

<p align="center"><strong>Figure 113. Default-deny control with no target authentication events.</strong></p>

This auxiliary check shows that the denied SSH path did not reach the authentication service, supporting the expected firewall behavior without constituting a completed brute-force detection test. It remains outside the selected 18-run evaluation set because its purpose was to check the policy boundary.

## Failure-Burst Target

S2 counts canonical SSH authentication failures from `/var/log/auth.log` with B0 requiring at least 5 failures within a 60-second window. The selected positive run, `S2_A1_RECOVERY2_20261126T035550Z` was evaluated as TP, while `S2_N_20261115T032104Z` was TN and the slow multi-user variant `S2_E1_20261116T134904Z` was FN.

<p align="center">
  <img src="../screenshots/04-s2/A13-S2-03__failed-auth-tp-evaluation__118.png" alt="Saved evaluation of the selected S2 failure-burst positive run">
</p>

<p align="center"><strong>Figure 118. Selected S2 positive evaluation.</strong></p>

For this recovery run, the evaluation records an S2 TP with a saved latency of **146.029 seconds** which includes the manually marked phase and the timing of collection and emission rather than measuring how long it took to crack a password.

<p align="center">
  <img src="../screenshots/04-s2/A13-S2-07__slow-multiuser-window-feature__134.png" alt="SSH failure count within the slow multi-user variant's detection window">
</p>

<p align="center"><strong>Figure 134. Failure count in the slow multi-user variant.</strong></p>

The slow variant remains below the failure threshold within the relevant window and therefore retains its FN outcome. Aggregating failures across users does not make this a dedicated password-spraying model and a successful multi-user run shown elsewhere cannot replace the result of this selected test.

## S2_CHAIN is a Separate Target

`S2_CHAIN` requires a stronger combination of evidence: authentication failures, an accepted `labuser` login, an impact event and a DMZ FIM observation for the same file path with a nonempty SHA-256 value within the defined 120-second interval. The accepted login uses a seeded lab credential and does not represent a password discovered through cracking.

The selected test, `S2_A2_20261115T061352Z`, was evaluated as FN for **S2_CHAIN** even though S2 component activity was present. A later development run, `S2_A2_20261115T091715Z`, demonstrates the intended correlation but its successful chain result remains auxiliary development evidence rather than a replacement for the selected test outcome.

<p align="center">
  <img src="../screenshots/04-s2/A13-S2-05__chain-test-fn-evaluation__125.png" alt="Saved false-negative evaluation for the selected S2_CHAIN test">
</p>

<p align="center"><strong>Figure 125. Selected S2_CHAIN test remains a false negative.</strong></p>

The saved evaluation explicitly identifies `S2_CHAIN` as the target and records no completed target incident so the available authentication and impact observations do not override its FN classification. Presenting this result separately from the successful development evidence preserves the distinction between 2 runs with different outcomes.

<p align="center">
  <img src="../screenshots/04-s2/A13-S2-04__chain-development-impact-and-fim__122.png" alt="Matching impact and FIM evidence from the later S2_CHAIN development run">
</p>

<p align="center"><strong>Figure 122. Impact and FIM in the later development run.</strong></p>

The matching file path and hash show how the development run connects the impact record with a FIM observation of the service-side change while the associated authentication and impact records provide the remote source and SSH account that FIM alone cannot identify.

After an SSH response test, verify restored access while the observation profile is still active before returning to `DEFAULT` so that the intended SSH deny is not mistaken for a failed rollback.

[All S2 screenshots](../screenshots/04-s2/README.md) · [Evaluation groups](../evaluation/README.md)
