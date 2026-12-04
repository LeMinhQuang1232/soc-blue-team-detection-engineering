# Evidence Index

The public collection contains **331 unchanged screenshots** with filenames retaining their original review identifiers and gaps in the numbering corresponding to private or contextual images excluded from publication. Evidence codes may repeat when a check spans several images so identify an individual screenshot by its unique three-digit image ID and file hash.

Four captions and evidence codes from the later GUI review were corrected after direct visual inspection while the source image bytes remained unchanged. Selected figures appear with analysis on the relevant content pages and the remaining screenshots are listed as supporting evidence in the group registers below.

Captions describe the images but do not independently verify a claim so interpret each screenshot alongside its run ID, the accompanying analysis and the stated scope of the observation.

| Group | Images | Scope |
|---|---:|---|
| [00-environment](00-environment/README.md) | 31 | Baseline services, interfaces and collection checks with later configuration reviews distinguished from the state of earlier runs |
| [01-baseline](01-baseline/README.md) | 8 | Frozen baseline and calibration records with baseline identifiers connecting reported thresholds to the settings used |
| [02-telemetry](02-telemetry/README.md) | 9 | Representative comparisons of raw and normalized records, limited to the samples shown rather than establishing complete collection |
| [03-s1](03-s1/README.md) | 19 | Positive, normal-control and missed-variant reconnaissance evidence with run IDs identifying the counts associated with each experiment |
| [04-s2](04-s2/README.md) | 31 | Authentication and impact/FIM evidence, keeping the selected `S2_CHAIN` FN separate from the later successful development run |
| [05-s3](05-s3/README.md) | 27 | Record-ownership effects, safe-profile controls and policy variants, with `WEB_POLICY` signals distinguished from the S3 target |
| [06-s4](06-s4/README.md) | 27 | Synthetic DNS transport, feature thresholds and B0/B1 tuning, separating receiver verification from detection outcomes |
| [07-s5](07-s5/README.md) | 23 | An inert upload-to-beacon sequence involving 2 actors on one host with the selected final test operating in alert-only mode |
| [08-s6](08-s6/README.md) | 20 | Campaign-stage ordering and component evidence for the selected S6 TP and TN |
| [09-response](09-response/README.md) | 24 | Response authorization, PF table and counter observations and fresh-connection recovery with historical reviews separated from current-state checks |
| [10-kibana](10-kibana/README.md) | 28 | Historical Elasticsearch/Kibana investigations, exact-event comparisons and dashboards covering selected records |
| [11-evaluation](11-evaluation/README.md) | 16 | Selected run outcomes, evaluation groups, threshold tuning and timing and coverage checks |
| [12-optional](12-optional/README.md) | 17 | Standalone endpoint FIM/Sysmon, later archive reviews, unit tests and offline reassembly checks, which are not additional S1–S6 test runs |
| [13-wazuh-gui](13-wazuh-gui/README.md) | 9 | Management and configuration review from December 3 without establishing that historical scenario alerts were indexed in the native Wazuh Indexer |
| [14-vm-configuration](14-vm-configuration/README.md) | 42 | Configuration screenshots taken during review with current NTP synchronization providing no retroactive correction to earlier source timestamps |

## Provenance and Scope

The following registers connect the screenshots to their source details, use in the documentation, and evaluation scope:

- **[Image manifest](manifest.json)** records the relative path, file size in bytes, SHA-256 hash, dimensions and assigned run IDs for all 331 screenshots.
- **[Inline figure mapping](figure-usage.json)** identifies where each selected image appears and what the accompanying analysis claims.
- **[Selected evaluation runs](../evaluation/selected-runs.md)** defines the 18 runs included in the reported metrics.
- **[Evidence boundaries](../docs/evidence-boundaries.md)** explains the distinctions between historical evidence, current-state checks, later imports and offline tests.

Private archives, credential-bearing source logs and the `supporting-private` directory are excluded from publication while some classified screenshots document auxiliary runs outside the selected metrics. No screenshot has been repainted or altered for this publication.

[Back to the project overview](../README.md).
