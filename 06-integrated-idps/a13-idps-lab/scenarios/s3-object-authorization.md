# S3 — Object-Level Authorization Violation

## Independent Ownership Contract

The lab assigns record 1 to `testerA` and record 2 to `testerB`. Nginx authenticates the HTTP actor and overwrites the backend identity header. The vulnerable application profile permits the controlled non-owner update; the safe profile enforces ownership.

S3 requires a non-owner POST to a known record, stable record ID and owner before/after, a changed value, and `actual_authz=allow`. This verifies the effect instead of treating every unusual URI or successful response as a BOLA incident.

## Selected Positive

In `S3_RESP_20261119T031224Z`, `testerA` changed record 2, which belongs to `testerB`.


![Record state before the non-owner update](../screenshots/05-s3/A13-S3-02__unauthorized-record-change-before__143.png)

**Figure 143. Record state before the non-owner update.**

The before-state establishes the protected record, its owner, and its existing value. Ownership is a fixed lab contract rather than a label supplied by the client generator.


![Record state after the unauthorized update](../screenshots/05-s3/A13-S3-02__unauthorized-record-change-after__144.png)

**Figure 144. Record state after the unauthorized update.**

The record keeps the same identity and owner while its value changes. Together with the authenticated non-owner and allowed application decision, this supplies the behavioral effect needed for S3. The selected evaluation is TP with 51.299 seconds of phase-to-emission latency.

## Safe Profile and Additional Controls

`S3_N3_20261116T154449Z` is the selected safe-profile TN: the non-owner update is denied and the value is unchanged.


![Safe-profile control evaluated against S3](../screenshots/05-s3/A13-S3-04__safe-profile-tn-evaluation__152.png)

**Figure 152. Safe-profile control evaluated against S3.**

The target remains negative because the unauthorized modification did not occur. This is a control for the ownership invariant, not a claim that all requests were ordinary or that no separate web-policy signal could exist.

Auxiliary checks cover an authorized owner update, an encoded non-owner POST, an encoded owner GET, and `DELETE /health`. URI normalization helps interpret the encoded path. An encoded owner GET or an invalid method can produce a `WEB_POLICY` signal while remaining TN for S3, because a forbidden record change was not established.

These experiments demonstrate a seeded authorization defect and its safe-profile control. They do not demonstrate SQL injection, remote code execution, or compromise of an external service.

[All S3 screenshots](../screenshots/05-s3/README.md) · [Specification checks](../docs/detection-engine.md)
