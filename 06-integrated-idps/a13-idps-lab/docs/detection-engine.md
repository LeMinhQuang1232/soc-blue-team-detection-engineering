# Detection and Correlation Logic

A13 combines three methods without forcing every scenario to use all three as independent decisions.

| Method | Implemented example | Evidence needed |
|---|---|---|
| Signature | Suricata SID 1000001 for `/a13-signature-check`; Wazuh authentication rules | A matching source event, rule identity, and context |
| Anomaly | Port fan-out, failed-auth count, DNS features, beacon timing/size/rarity | Window features compared with the frozen baseline |
| Specification | Actor/owner authorization, allowed HTTP methods/paths, DNS zone/type contract | A declared contract and observed fields/effect |

A marker alert demonstrates signature visibility. It does not prove SQL injection, BOLA, malware execution, or compromise. Wazuh rule 110101 wraps a runner detection; its alert is not a second independent detection of the behavior.

## Frozen Baseline B0

The selected original baseline is `B-e023699cb9732ae9`. The normal feature window is 60 seconds; the S6 campaign window is 600 seconds.

| Gate | B0 value |
|---|---:|
| Distinct denied destination ports | 4 |
| Denied event count | 22 |
| SSH failed-auth count | 5 |
| DNS query count | 52 |
| DNS maximum label length | 44 |
| Mean longest-label entropy | 3.5299977471350976 |
| Unique qname ratio | 0.8 |
| Paired beacon requests | 8 |
| Maximum interval CV | 0.25 |
| Maximum response-size CV | 0.15 |
| Maximum baseline URI frequency | 0.01 |

A frozen flag means a snapshot was locked. It does not by itself prove that calibration and test data were independent. Unit-test thresholds are fixture values and are not this production-of-the-lab baseline.


![Frozen baseline and calibration record](../screenshots/01-baseline/A13-BASE-02__frozen-baseline-thresholds-and-calibration__075.png)

**Figure 075. Frozen baseline and calibration record.**

The snapshot fixes the thresholds and URI-frequency reference used by the selected runs. Keeping its ID with each result is essential: S4 post-tuning changes one threshold and must be evaluated under a separate baseline.

## Scenario Conditions

* **S1:** both denied-port diversity and denied-event count must pass; a subsequent permitted HTTP/DNS observation completes the deny-fan-out-to-service incident.
* **S2:** failed-auth count reaches its threshold in the window. `S2_CHAIN` separately requires accepted seeded authentication, synthetic file impact, and matching FIM path/hash within the defined interval.
* **S3:** a non-owner POST changes the expected owner's synthetic record in the vulnerable profile. The detector checks record identity/ownership and actual before/after values, rather than trusting HTTP 200 alone.
* **S4:** count, maximum label length, mean entropy, and unique-qname ratio pass together. `DNS_POLICY` is a separate specification output, not an alternative name for S4.
* **S5:** a verified mismatch upload by `testerA` precedes eight or more paired `testerB` beacon requests on the same source/target within 60 seconds, with timing, size, and rarity gates.
* **S6:** reconnaissance precedes the SSH/file/FIM credential stage, which precedes verified web-record impact on the same source/asset within 600 seconds.

S5's URI rarity field is the baseline relative frequency, so lower values are rarer. Missing response-byte values can become zero in the recovered code; a zero size CV must therefore be interpreted alongside field completeness, not as independent proof of stable payload size.

## Campaign and Response Scope

`CHAIN_OBSERVE` prevents component S1/S2/S3 incidents from triggering early containment. The complete S6 target is required. An optional campaign marker can strengthen the SSH-to-web join, but the selected positive run has `marker_checked=false`.

The recovered runner limits operations to source `192.168.10.10` and target `192.168.20.10`. It emits at most one incident per target type in a run. Confidence strings are lab rule descriptions, not calibrated probabilities.

Read the [source provenance](../src/README.md), [individual scenarios](../scenarios/README.md), and [miss/tuning analysis](../evaluation/tuning-and-misses.md) before interpreting a detection as a general capability.

[Back to the project overview](../README.md).
