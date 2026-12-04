# S3 — Object-Level Authorization Violation

## Ownership and Authorization Contract

The lab assigns record 1 to `testerA` and record 2 to `testerB` while Nginx authenticates the HTTP actor and overwrites the identity header passed to the backend. The vulnerable application profile allows the controlled non-owner update whereas the safe profile enforces the ownership rule.

An S3 detection requires a non-owner POST to a known record with the record ID and owner unchanged between the before-and-after states, a modified value and `actual_authz=allow`. These conditions verify that an unauthorized modification actually occurred rather than treating an unusual URI or a successful HTTP response alone as a BOLA incident.

## Selected Positive Run

The selected positive run, `S3_RESP_20261119T031224Z`, records `testerA` changing record 2 even though the ownership contract assigns that record to `testerB`.

<p align="center">
  <img src="../screenshots/05-s3/A13-S3-02__unauthorized-record-change-before__143.png" alt="Record identity, owner, and value before the non-owner update">
</p>

<p align="center"><strong>Figure 143. Record state before the non-owner update.</strong></p>

The initial state establishes the record's identity, owner and existing value providing the reference against which the later modification is checked. Expected ownership comes from the fixed lab contract rather than a label supplied by the client generator.

<p align="center">
  <img src="../screenshots/05-s3/A13-S3-02__unauthorized-record-change-after__144.png" alt="Record state after the unauthorized update with identity and owner preserved">
</p>

<p align="center"><strong>Figure 144. Record state after the unauthorized update.</strong></p>

The unchanged record ID and owner, the modified value and the authenticated non-owner's allowed application decision together establish the effect required for S3. The selected run is evaluated as TP with a saved latency of **51.299 seconds** from the marked phase start to the emission of the target detection.

## Safe Profile and Additional Controls

In the selected safe-profile run, `S3_N3_20261116T154449Z`, the application denies the non-owner update and preserves the original value, resulting in a TN evaluation for S3.

<p align="center">
  <img src="../screenshots/05-s3/A13-S3-04__safe-profile-tn-evaluation__152.png" alt="True-negative S3 evaluation under the safe application profile">
</p>

<p align="center"><strong>Figure 152. Safe-profile control evaluated against S3.</strong></p>

The result remains negative for S3 because the unauthorized record modification did not occur, supporting the ownership control for this tested request. It does not imply that every request was ordinary or that a separate web-policy signal could not be present.

Auxiliary checks cover an authorized owner update, an encoded non-owner POST, an encoded owner GET and `DELETE /health`, allowing the recorded behavior to be compared across different actors, paths and methods. URI normalization helps interpret the encoded paths while an encoded owner GET or an invalid method can produce a `WEB_POLICY` signal and still remain TN for S3 because no forbidden record change was established.

These experiments demonstrate the seeded authorization defect and its safe-profile control without establishing SQL injection, remote code execution or compromise of an external service.

[All S3 screenshots](../screenshots/05-s3/README.md) · [Specification checks](../docs/detection-engine.md)
