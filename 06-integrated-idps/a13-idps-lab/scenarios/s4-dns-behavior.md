# S4 — DNS Tunneling-Like Behavior and Tuning

## Controlled Payload and Gates

The Windows client encodes a synthetic 2,048-byte payload into queries in the owned `a13.test` zone. A lab receiver checks sequence completeness and the reconstructed checksum. This demonstrates query-based transport inside the lab; it is not Internet data exfiltration.

B0 requires all four features within 60 seconds:

| Feature | B0 gate |
|---|---:|
| Query count | ≥ 52 |
| Maximum label length | ≥ 44 |
| Mean label entropy | ≥ 3.5299977471 |
| Unique-name ratio | ≥ 0.8 |

Entropy is a Shannon-entropy feature of query labels. A long label by itself is insufficient. `DNS_POLICY`, which checks permitted zone/type, is a separate specification signal.

## Positive and Normal Control

`S4_A1_20261118T141249Z` produced TP. The receiver preserved 66 fragments, sequence 0–65, and a matching reconstructed checksum. `S4_N_20261118T135743Z` included ordinary app names and long backup-like labels and produced TN.


![Receiver verification for the positive S4 run](../screenshots/06-s4/A13-S4-02__saved-receiver-fragments-and-checksum__172.png)

**Figure 172. Receiver verification for the positive S4 run.**

The complete fragment sequence and checksum corroborate the synthetic behavior independently of the detector label. They establish what was sent and reconstructed; the feature and incident records separately establish detection.

## Shorter-Label Miss and Retest

The variant `S4_E1_20261119T134433Z` delivered the same-sized synthetic payload using 164 shorter fragments. Its peak window had 59 queries, maximum label length 20, mean entropy about 3.816, and unique ratio 1. The label-length gate failed, and the confirmed run was FN.


![Pre-tuning DNS gates and observed peak](../screenshots/06-s4/A13-S4-05__pretune-thresholds-and-peak__184.png)

**Figure 184. Pre-tuning DNS gates and observed peak.**

The other DNS features do not compensate for maximum label length 20 being below B0’s 44. The receiver still confirms delivery, so the missing target incident is retained as a detector miss rather than dismissed as an unexecuted test.

B1 (`B-S4E1-CAND-20261119T141025Z`) changes only `dns_max_label` from 44 to 20. `S4_E1_POSTTUNE_20261119T144838Z` then produced TP, with 164 reconstructed fragments and the same payload SHA-256:

`5617bdcad5a90ed33516d60770271aef100e509eb5796e6fa17fb319699bd5ed`


![Post-tuning receiver check and target result](../screenshots/06-s4/A13-S4-06__posttune-receiver-and-tp-evaluation__192.png)

**Figure 192. Post-tuning receiver check and target result.**

The matching payload and fragment count make the before/after comparison meaningful. This is a retest of a known missed variant under a new baseline. No normal B1 retest is present in the selected set, so the evidence supports restored coverage for this case without proving unchanged false-positive behavior.

[All S4 screenshots](../screenshots/06-s4/README.md) · [Tuning and misses](../evaluation/tuning-and-misses.md)
