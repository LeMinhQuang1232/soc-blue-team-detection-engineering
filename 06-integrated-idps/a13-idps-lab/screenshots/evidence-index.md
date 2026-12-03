# Evidence Index

The public set contains **331 unchanged screenshots**. Filenames retain the original review identifiers; missing numeric IDs refer to excluded private/context images, not silently missing public files. Evidence codes can repeat across a multi-image check, so use the unique three-digit image ID and file hash. Four late GUI captions/codes were corrected after direct visual inspection; source image bytes are unchanged.

Selected embedded figures receive analysis on the corresponding content page. The remaining images are supporting material in the group registers below. Original captions are descriptive, not independent verification of a claim. Read the explicit scope and run IDs.

| Group | Images | Scope |
|---|---:|---|
| [00-environment](00-environment/README.md) | 31 | Baseline services, interfaces and collection checks. Later configuration reviews are not proof of earlier run state. |
| [01-baseline](01-baseline/README.md) | 8 | Frozen baseline and calibration references. Baseline identity must accompany reported thresholds. |
| [02-telemetry](02-telemetry/README.md) | 9 | Representative normalized/raw source comparisons. One-to-one samples do not prove global completeness. |
| [03-s1](03-s1/README.md) | 19 | Reconnaissance positive, normal and missed-variant evidence. Read the run ID before comparing counts. |
| [04-s2](04-s2/README.md) | 31 | Authentication and impact/FIM evidence. Selected S2_CHAIN FN and later development success are different runs. |
| [05-s3](05-s3/README.md) | 27 | Record-ownership effects, safe controls and policy variants. WEB_POLICY is not the S3 target. |
| [06-s4](06-s4/README.md) | 27 | Synthetic DNS transport, feature gates and B0/B1 tuning. Receiver success and detection are separate claims. |
| [07-s5](07-s5/README.md) | 23 | Inert upload-to-beacon sequence on one host with two actors. The selected final test is alert-only. |
| [08-s6](08-s6/README.md) | 20 | Campaign stage ordering, selected target TP/TN and component evidence. |
| [09-response](09-response/README.md) | 24 | Response authorization, table/counter evidence and fresh-connection recovery. Current state and historical review are distinguished. |
| [10-kibana](10-kibana/README.md) | 28 | Historical Elasticsearch/Kibana investigation, exact-event comparison and scoped dashboards. |
| [11-evaluation](11-evaluation/README.md) | 16 | Selected run outcomes, grouping, tuning and timing/coverage checks. |
| [12-optional](12-optional/README.md) | 17 | Standalone endpoint FIM/Sysmon, later archive review, unit tests and offline reassembly. These are not additional S1–S6 test runs. |
| [13-wazuh-gui](13-wazuh-gui/README.md) | 9 | December 3 management/configuration review. It does not establish historical scenario-alert indexing in the native indexer. |
| [14-vm-configuration](14-vm-configuration/README.md) | 42 | Configuration screenshots taken during review. Current NTP status does not correct past source times. |

## Provenance and Scope

* [Image manifest](manifest.json) — all 331 relative paths, bytes, SHA-256 values, dimensions and assigned run IDs.
* [Inline figure mapping](figure-usage.json) — where a selected image is embedded and what the attached analysis claims.
* [Selected evaluation runs](../evaluation/selected-runs.md) — authoritative membership of the 18-run metric cohort.
* [Evidence boundaries](../docs/evidence-boundaries.md) — historical/current/imported/offline distinctions.

Private archives, source credential logs and supporting-private are excluded. A classified screenshot may show an auxiliary run outside the selected metrics. No screenshot has been repainted or altered for this publication.

[Back to the project overview](../README.md).
