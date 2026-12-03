# S5 — Safe Upload Mismatch and Same-Host Beacon Correlation

## What the Experiment Represents

S5 models an upload followed by periodic HTTP activity from a second actor on the **same Windows VM**. Local account `a13_upload` sends the upload as HTTP actor `testerA`; local account `a13_beacon` sends requests as `testerB`. Both use `192.168.10.10` to reach DMZ `192.168.20.10` through pfSense.

There is no second endpoint, reverse delivery from DMZ to Windows, executable launch, real malware, or Internet C2. The recovered runner explicitly records `same_host_ip=true` and `endpoint_separation=false`. Windows local accounts and HTTP actors are different identity layers, connected by the client audit where evidence is available.

## Upload Fixture

The mismatch fixture is a 33-byte literal named `cv.pdf`, with declared type `application/pdf`:

```text
MZ-A13-SIMULATION-NOT-PE-%PDF-1.5
```

Its SHA-256 is `6b671620462694990bc2eef137a9556195b00a5d7d8f1be94c0f899a67fa8b91`. It begins with `MZ`; `%PDF-` begins at offset 25. These bytes are an inert signature mismatch, not a valid PE executable or a valid PDF parser result. The service records `safe_fixture=true`, `stored=false`, and `executed=false`, returning HTTP 202.


![Application audit of the inert upload fixture](../screenshots/07-s5/A13-S5-03__upload-mismatch-audit-a__200.png)

**Figure 200. Application audit of the inert upload fixture.**

The service-side record identifies testerA, the upload request ID, HTTP 202 and the mismatched fixture fields. Windows-account attribution comes from the separate client audit, not this application record. The fixture is not stored or executed.

## Pairing and Detection Conditions

Nginx Basic Authentication verifies the HTTP actor. It overwrites the backend actor header and records the request ID. The ID is a correlation key, not an authentication mechanism.

The recovered runner requires a unique app/access-log pair for each request, matching request ID, actor, status, source, target, and timestamps within one second. Upload pairing requires `testerA`, POST `/lab/cv-upload`, HTTP 202, and the fixture fields above. Beacon pairing requires `testerB`, GET `/lab/beacon`, and HTTP 200.

At least eight paired beacons must follow the upload within 60 seconds. The remaining gates are interval coefficient of variation (CV) ≤ 0.25, response-size CV ≤ 0.15, and `/lab/beacon` baseline frequency ≤ 0.01. Pair time is the later app/access time; gaps must be positive. The implementation converts absent/unparseable byte counts to zero, so a passing size CV cannot independently prove complete size measurement.


![Upload-to-beacon ordering and paired timing](../screenshots/07-s5/A13-S5-04-S5-05__paired-requests-and-beacon-timing__203.png)

**Figure 203. Upload-to-beacon ordering and paired timing.**

The recorded sequence supports upload-before-beacon ordering on the same host. App timestamps retain finer precision than the second-resolution Nginx timestamps. The saved detailed interval CV is about 0.0338; recomputing only the integer-second access-log gaps gives about 0.1054. Both pass, but they are different time bases.


![Correlated S5 incident](../screenshots/07-s5/A13-S5-08__correlated-s5-incident__206.png)

**Figure 206. Correlated S5 incident.**

The incident joins CV_UPLOAD_MISMATCH and HTTP_BEACON with source references. The selected final test, S5_FINAL_TEST_20261124T150250Z, is TP and alert-only. Nine selected request IDs cover one upload and eight beacons, each with app and Nginx evidence; that is scoped request coverage, not a claim that every historical event was collected.

## Controls and Timing

| Run | Purpose | Fixture / actor change | Result |
|---|---|---|---|
| `S5_FINAL_TEST_20261124T150250Z` | test | Mismatch upload by A; beacons by B | TP |
| `S5_CV_2USER_N2R_20261124T135051Z` | validation | Normal PDF-prefixed inert fixture; two actors | TN |
| `S5_SAME_ACTOR_20261124T144754Z` | validation | Mismatch upload; beacons by the same HTTP actor | TN |

The normal fixture is 38 bytes, begins `%PDF-1.5`, has `starts_mz=false`, and places the PDF marker at offset 0. The same-actor control tests the two-actor gate rather than an absence of traffic.


![Same-actor validation control](../screenshots/07-s5/A13-S5-10__same-actor-validation-tn__216.png)

**Figure 216. Same-actor validation control.**

The saved TN shows that mismatch-plus-periodicity alone does not satisfy the selected S5 contract when the second actor requirement is absent. This validation result is reported separately from the single positive test; merging them would overstate independent test coverage.

In the final test, the app upload is timestamped 15:04:35.041619Z and the last app beacon 15:05:09.437485Z: 34.396 seconds apart. The saved evaluation latency is **40.859 seconds**, measured from the later manual ATTACK_START at 15:04:37.702978Z to emitted detection at 15:05:18.561581Z. It must not be labeled upload-to-detection latency.

## Separate Response and Candidate Review

The auxiliary `S5_CV_2USER_BLOCK_20261124T141257Z` demonstration uses TTL 300 seconds. PF containment blocks both users because enforcement uses their shared source IP. Client observations show HTTP failure during blocking and HTTP 200 after recovery. This response run is outside the selected 18-run metrics.

`S5_E1_VAL2_20261124T135936Z` is a validation artifact for reviewing candidate source IP/path/fixture hash values. Its decision is `review_only` for the isolated lab. These values are not confirmed malware IOCs; destination assets, the administration host, and user names must not be promoted into a network blocklist.

[All S5 screenshots](../screenshots/07-s5/README.md) · [Two-user response](../docs/active-response.md) · [S5 endpoint coverage limits](../evaluation/measurement-notes.md)
