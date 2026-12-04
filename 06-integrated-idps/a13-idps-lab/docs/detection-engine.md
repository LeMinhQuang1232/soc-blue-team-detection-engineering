# Detection and Correlation Logic

A13 combines signature, anomaly and specification-based detection. Each scenario uses the methods relevant to the behavior being tested rather than treating all 3 as independent decisions in every case.

| Method | Implementation in A13 | Required evidence |
|---|---|---|
| Signature | Suricata SID `1000001` for `/a13-signature-check` and Wazuh authentication rules | The matching source event, rule identity and surrounding context |
| Anomaly | Destination-port fan-out, failed-authentication counts, DNS features and beacon timing, size, and rarity | Features measured within a defined window and compared with the frozen baseline |
| Specification | Actor and record-owner authorization, permitted HTTP methods and paths and DNS zone and query-type rules | The declared contract, observed event fields and resulting behavior |

The Suricata marker alert confirms that the signature is visible to the sensor. It does not establish SQL injection, BOLA, malware execution or a successful compromise.

Similarly, Wazuh rule `110101` turns a detection emitted by the Python runner into a Wazuh alert. The runner output and its corresponding Wazuh alert represent the same detection, not 2 independent confirmations.

## Frozen Baseline B0

The original frozen baseline, B0 has the identifier `B-e023699cb9732ae9`. The standard feature window is 60 seconds while S6 uses a 600-second window to correlate the campaign stages.

| Detection setting | B0 value |
|---|---:|
| Distinct denied destination ports | 4 |
| Denied event count | 22 |
| SSH failed-authentication count | 5 |
| DNS query count | 52 |
| DNS maximum label length | 44 |
| Mean longest-label entropy | 3.5299977471350976 |
| Unique qname ratio | 0.8 |
| Paired beacon requests | 8 |
| Maximum interval CV | 0.25 |
| Maximum response-size CV | 0.15 |
| Maximum baseline URI frequency | 0.01 |

CV means coefficient of variation. Here, it describes the variation in beacon intervals and response sizes.

Freezing the baseline keeps its settings fixed for the selected runs. The frozen flag alone does not establish that calibration data and test data were collected independently. Unit tests also use their own fixture thresholds which are separate from the B0 settings used in the recorded experiments.

<p align="center">
  <img src="../screenshots/01-baseline/A13-BASE-02__frozen-baseline-thresholds-and-calibration__075.png" alt="Frozen baseline thresholds and calibration record">
</p>

<p align="center"><strong>Figure 075. Frozen baseline and calibration record.</strong></p>

The record shows the threshold snapshot and URI-frequency reference used by the selected runs. Each result retains its baseline identifier so that the detection settings can be traced. The S4 post-tuning test uses a separate baseline because 1 threshold was changed.

## Scenario Conditions

- **S1 — Reconnaissance:** Both the number of distinct denied destination ports and the total denied-event count must meet their baseline conditions. A subsequent permitted HTTP or DNS observation completes the incident sequence from denied-port fan-out to service access.

- **S2 — SSH authentication:** The failed-authentication count must reach its threshold within the feature window. The separate `S2_CHAIN` condition additionally requires accepted seeded authentication, synthetic file impact and a matching FIM path and hash within the defined interval.

- **S3 — Record authorization:** In the vulnerable profile, a POST from a non-owner must change another owner's synthetic record. The detector checks record identity, ownership and the actual before-and-after values. An HTTP `200` response alone is insufficient.

- **S4 — DNS behavior:** Query count, maximum label length, mean entropy and unique-qname ratio must all satisfy their thresholds. `DNS_POLICY` is a separate specification-based output and should not be treated as another name for S4.

- **S5 — Upload-to-beacon sequence:** An upload by `testerA` must first be verified as a mismatch. It must then be followed by at least 8 paired beacon requests from `testerB` using the same source and target within 60 seconds. The beacon sequence must also satisfy the timing, response-size and URI-rarity conditions.

- **S6 — Multistage campaign:** Reconnaissance must precede the SSH, file-impact and FIM credential stage. That stage must then precede verified web-record impact. The stages must involve the same source and asset within 600 seconds.

For S5, URI rarity is measured using the URI's relative frequency in the baseline. A lower frequency means the URI is rarer.

The recovered runner can substitute zero when response-byte values are missing. Response-size CV must therefore be interpreted alongside field completeness. A zero CV alone does not confirm that the observed payload sizes were consistently measured.

## Campaign and Response Scope

Under `CHAIN_OBSERVE`, component S1, S2 and S3 incidents do not trigger early containment. Response waits for the complete S6 incident so that the campaign stages can be observed and correlated.

An optional campaign marker can provide additional support for the SSH-to-web association. However, the selected positive run records `marker_checked=false` so that result does not include marker-based verification.

The recovered runner restricts operations to source `192.168.10.10` and target `192.168.20.10`. Within a run, it emits at most one incident for each target type. Its confidence labels describe the lab's rule conditions and are not calibrated probabilities.

See the [source provenance](../src/README.md) for implementation details, the [individual scenarios](../scenarios/README.md) for test conditions and the [miss and tuning analysis](../evaluation/tuning-and-misses.md) for observed limitations.

[Back to the project overview](../README.md).
