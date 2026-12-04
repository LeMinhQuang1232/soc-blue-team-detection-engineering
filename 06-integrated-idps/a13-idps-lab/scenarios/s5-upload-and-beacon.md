# S5 — Safe Upload Mismatch and Same-Host Beacon Correlation

## What the Experiment Represents

S5 models an upload followed by periodic HTTP requests from a second actor on the **same Windows VM**. The local account `a13_upload` submits the upload as HTTP actor `testerA`, while `a13_beacon` sends the subsequent requests as `testerB` with both using source `192.168.10.10` to reach DMZ `192.168.20.10` through pfSense.

The experiment does not involve a second endpoint, reverse delivery from DMZ to Windows, executable launch, real malware or Internet C2 and the recovered runner explicitly records `same_host_ip=true` and `endpoint_separation=false`. Windows accounts and HTTP actors remain separate identity layers with the client audit providing the connection between them where supporting evidence is available.

## Upload Fixture

The mismatch fixture is a **33-byte literal** submitted as `cv.pdf` with the declared content type `application/pdf`:

```text
MZ-A13-SIMULATION-NOT-PE-%PDF-1.5
```

Its SHA-256 is `6b671620462694990bc2eef137a9556195b00a5d7d8f1be94c0f899a67fa8b91` with `MZ` at the beginning and `%PDF-` starting at byte offset 25. These bytes form an inert signature-mismatch fixture rather than a valid PE executable or a successfully parsed PDF document, the service returns HTTP `202` while recording `safe_fixture=true`, `stored=false` and `executed=false`.

<p align="center">
  <img src="../screenshots/07-s5/A13-S5-03__upload-mismatch-audit-a__200.png" alt="Application audit identifying the inert upload fixture and its mismatch fields">
</p>

<p align="center"><strong>Figure 200. Application audit of the inert upload fixture.</strong></p>

The application record identifies HTTP actor `testerA`, the upload request ID, the HTTP `202` response and the fixture's mismatch fields, while also recording that the content was neither stored nor executed. Attribution to a Windows account requires the separate client audit because that identity is not established by the application record alone.

## Pairing and Detection Conditions

Nginx Basic Authentication verifies the HTTP actor before forwarding the request, overwrites the backend actor header and records the request ID used to connect related observations. The request ID therefore serves as a correlation key without acting as an authentication mechanism.

The recovered runner requires a unique application/access-log pair for each request with matching request ID, actor, status, source/target and timestamps no more than one second apart. A qualifying upload must use `testerA`, POST `/lab/cv-upload`, return HTTP `202` and satisfy the documented fixture fields, while a qualifying beacon must use `testerB`, GET `/lab/beacon` and return HTTP `200`.

At least **8 paired beacons** must follow the upload within **60 seconds** with an interval coefficient of variation (CV) no greater than `0.25`, response-size CV no greater than `0.15` and a baseline frequency for `/lab/beacon` no greater than `0.01`. Each pair uses the later of its application and access-log timestamps and the intervals between paired observations must be positive.

The implementation converts absent or unparseable byte counts to zero so a passing response-size CV must be interpreted alongside field completeness rather than treated as independent confirmation that every response size was measured.

<p align="center">
  <img src="../screenshots/07-s5/A13-S5-04-S5-05__paired-requests-and-beacon-timing__203.png" alt="Paired upload and beacon requests showing their order and timing">
</p>

<p align="center"><strong>Figure 203. Upload-to-beacon ordering and paired timing.</strong></p>

The paired records support upload-before-beacon ordering on the shared host with application timestamps retaining finer precision than the second-resolution Nginx timestamps. The saved detailed interval CV is approximately **0.0338**, while recalculating from integer-second access-log gaps gives approximately **0.1054** with both values passing the threshold despite using different time bases.

<p align="center">
  <img src="../screenshots/07-s5/A13-S5-08__correlated-s5-incident__206.png" alt="S5 incident correlating the upload mismatch with subsequent HTTP beacon activity">
</p>

<p align="center"><strong>Figure 206. Correlated S5 incident.</strong></p>

The incident links `CV_UPLOAD_MISMATCH` and `HTTP_BEACON` through their source references with the selected final test, `S5_FINAL_TEST_20261124T150250Z`, evaluated as TP and operated in alert-only mode. Its 9 selected request IDs cover one upload and eight beacons, each supported by application and Nginx records, establishing coverage for those requests without claiming that every historical event was collected.

## Controls and Timing

| Run | Purpose | Fixture or actor condition | Result |
|---|---|---|---|
| `S5_FINAL_TEST_20261124T150250Z` | test | Mismatch upload by `testerA`, followed by beacons from `testerB` | TP |
| `S5_CV_2USER_N2R_20261124T135051Z` | validation | Normal PDF-prefixed inert fixture with two HTTP actors | TN |
| `S5_SAME_ACTOR_20261124T144754Z` | validation | Mismatch upload and beacons from the same HTTP actor | TN |

The normal control uses a **38-byte inert fixture** beginning with `%PDF-1.5` with `starts_mz=false` and the PDF marker at offset 0. The same-actor control still generates upload and beacon traffic but tests whether the required distinction between the two HTTP actors is enforced.

<p align="center">
  <img src="../screenshots/07-s5/A13-S5-10__same-actor-validation-tn__216.png" alt="True-negative validation result when the upload and beacons use the same HTTP actor">
</p>

<p align="center"><strong>Figure 216. Same-actor validation control.</strong></p>

The saved TN shows that an upload mismatch followed by periodic requests does not satisfy the selected S5 contract when the second-actor condition is absent. This validation result remains separate from the single positive test so that the controls are not presented as additional independent test coverage.

In the final test, the application timestamps the upload at `15:04:35.041619Z` and the last beacon at `15:05:09.437485Z`, giving a source-behavior span of **34.396 seconds**. The saved evaluation latency of **40.859 seconds** instead runs from the later manual `ATTACK_START` at `15:04:37.702978Z` to detection emission at `15:05:18.561581Z` and must therefore not be labeled upload-to-detection latency.

## Separate Response Demonstration and Candidate Review

The auxiliary response run, `S5_CV_2USER_BLOCK_20261124T141257Z`, uses a TTL of **300 seconds** and demonstrates containment of both users through their shared source IP. Client observations show HTTP failures during blocking and HTTP `200` responses after recovery while this response run remains outside the selected 18-run metrics.

The separate validation artifact, `S5_E1_VAL2_20261124T135936Z`, reviews candidate source-IP, path and fixture-hash values and records a `review_only` decision for the isolated lab. These values are not confirmed malware IOCs, and destination assets, the administration host, and user names must not be promoted into a network blocklist.

[All S5 screenshots](../screenshots/07-s5/README.md) · [Two-user response](../docs/active-response.md) · [S5 endpoint coverage limits](../evaluation/measurement-notes.md)
