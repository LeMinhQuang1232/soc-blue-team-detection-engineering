# S4 — DNS Tunneling-Like Behavior and Tuning

## Controlled Payload and Detection Conditions

The Windows client encodes a synthetic **2,048-byte payload** into DNS queries within the lab-controlled `a13.test` zone while a receiver checks the fragment sequence and the checksum of the reconstructed payload. This demonstrates query-based data transfer inside the lab rather than Internet data exfiltration.

Under B0, all 4 feature conditions must be satisfied within the same 60-second window:

| Feature | B0 threshold |
|---|---:|
| Query count | ≥ 52 |
| Maximum label length | ≥ 44 |
| Mean label entropy | ≥ 3.5299977471 |
| Unique-name ratio | ≥ 0.8 |

The entropy feature uses Shannon entropy calculated from query labels while the combined conditions prevent a long label alone from satisfying S4. `DNS_POLICY` separately checks whether the zone and query type comply with the permitted DNS contract and remains a specification signal distinct from the S4 anomaly detection.

## Positive Run and Normal Control

The positive run, `S4_A1_20261118T141249Z` was evaluated as TP with the receiver recording **66 fragments**, a complete sequence from **0 to 65** and a matching reconstructed checksum. The normal control, `S4_N_20261118T135743Z`, included ordinary application names and long backup-like labels and was evaluated as TN.

<p align="center">
  <img src="../screenshots/06-s4/A13-S4-02__saved-receiver-fragments-and-checksum__172.png" alt="Receiver fragment sequence and checksum verification for the positive S4 run">
</p>

<p align="center"><strong>Figure 172. Receiver verification for the positive S4 run.</strong></p>

The complete fragment sequence and matching checksum confirm the synthetic payload transfer independently of the detector's label while the saved feature and incident records provide the separate evidence needed to establish whether S4 was detected.

## Shorter-Label Miss and Retest

The variant `S4_E1_20261119T134433Z` delivered the same-sized synthetic payload using **164 shorter fragments** but was evaluated as FN after failing B0's label-length condition. Its peak window contained **59 queries**, a maximum label length of **20**, mean entropy of approximately **3.816** and a unique-name ratio of **1**.

<p align="center">
  <img src="../screenshots/06-s4/A13-S4-05__pretune-thresholds-and-peak__184.png" alt="B0 DNS thresholds compared with the observed peak features of the shorter-label variant">
</p>

<p align="center"><strong>Figure 184. Pre-tuning DNS thresholds and observed peak.</strong></p>

Because all 4 conditions must be satisfied together, the passing query-count, entropy and uniqueness values cannot compensate for a maximum label length of 20 against B0's threshold of 44. The receiver still confirms delivery of the payload so the absent target incident remains a detector miss rather than evidence that the test was not executed.

Baseline B1, identified as `B-S4E1-CAND-20261119T141025Z`, changes only `dns_max_label` from 44 to 20 while preserving the remaining DNS thresholds. The retest, `S4_E1_POSTTUNE_20261119T144838Z`, then produced TP with **164 reconstructed fragments** and the same payload SHA-256:

```text
5617bdcad5a90ed33516d60770271aef100e509eb5796e6fa17fb319699bd5ed
```

<p align="center">
  <img src="../screenshots/06-s4/A13-S4-06__posttune-receiver-and-tp-evaluation__192.png" alt="Post-tuning receiver verification and true-positive S4 evaluation">
</p>

<p align="center"><strong>Figure 192. Post-tuning receiver check and target result.</strong></p>

The matching payload hash and fragment count support the before-and-after comparison with the TP demonstrating restored detection for this known shorter-label variant under B1. Since the selected set contains no normal B1 retest, the result does not establish that false-positive behavior remained unchanged after tuning.

[All S4 screenshots](../screenshots/06-s4/README.md) · [Tuning and misses](../evaluation/tuning-and-misses.md)
