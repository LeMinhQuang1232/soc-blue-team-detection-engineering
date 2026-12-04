# Kibana Investigation and Event Comparison

Kibana provides the historical investigation interface for A13 by querying the Elasticsearch `a13-events-*` indexes populated by the Logstash pipelines. The native Wazuh Dashboard connects to a different indexer so its results must be interpreted separately from the data available in Kibana.

## Start with a Run

Select the `A13 events` data view and set an absolute time range that covers the saved run. The screenshots display timestamps in UTC+07:00 while the run artifacts also preserve UTC so account for the timezone difference once when comparing records rather than manually shifting a timestamp and applying the browser offset again.

Start by filtering on the run identifier:

```kql
run_id : "S6_A1_REDO4_20261125T141419Z"
```

To inspect the S6 campaign outcome, narrow the query to incident records with the matching target:

```kql
run_id : "S6_A1_REDO4_20261125T141419Z"
and a13_kind : "incident"
and target_type : "S6"
```

Expand the matching document and inspect `incident_id`, `event_id`, `constituent_event_ids`, `detail.stages` then compare the incident with its associated response and verification records. Keep the identifiers distinct during this comparison because Wazuh's `id`, the A13 `event_id` and Elasticsearch's `_id` serve different purposes and should not be used interchangeably.

<p align="center">
  <img src="../screenshots/10-kibana/A13-KIB-03__expanded-s6-incident-b__273.png" alt="Expanded S6 campaign incident in Kibana">
</p>

<p align="center"><strong>Figure 273. Expanded S6 campaign incident in Kibana.</strong></p>

The expanded document exposes the incident's run identifier, target and constituent references allowing the result to be traced beyond a dashboard count. Compare these fields with the saved run artifacts before assigning the scenario outcome so that the indexed incident remains linked to the evidence collected during that run.

## Compare the Negative Target

Use the same incident and target filters with the selected negative run:

```kql
run_id : "S6_N4_SYNCED_20261126T093425Z"
and a13_kind : "incident"
and target_type : "S6"
```

No matching S6 incident is expected for this selected true-negative result but that absence applies specifically to the complete campaign target. Remove the `target_type : "S6"` condition to inspect any component incidents within the run since an empty campaign query does not mean that no traffic was generated or that no other detections occurred.

## Trace a Custom Detection Across Layers

The recorded `DNS_POLICY` example can be followed from the runner output through the Wazuh alert to the indexed document using the same A13 event identifier:

```text
21e549d3867a9c3ee7201652d13cc58f60c3208f952876decfc4ee1a5b5c57c6
```

The runner emitted the event on November 25, 2026 at `14:15:28.973684Z` followed by a Manager alert timestamp of `14:15:29.636Z` with Wazuh ID `1795616129.335006` and rule `110101`. The indexed document retains the original A13 event ID, linking these records to the same custom detector observation rather than to the later S6 campaign incident.

<p align="center">
  <img src="../screenshots/10-kibana/A13-KIB-08__original-wazuh-alert-output__300.png" alt="Wazuh alert containing the custom DNS_POLICY detection">
</p>

<p align="center"><strong>Figure 300. Wazuh alert containing the custom DNS_POLICY detection.</strong></p>

The alert shows that Wazuh Manager recognized the custom detector record and associated it with rule `110101` and a Manager timestamp. Its retained A13 event ID provides a direct link to the emitted record, making the comparison more reliable than matching timestamps alone.

<p align="center">
  <img src="../screenshots/10-kibana/A13-KIB-08__matching-event-discover-query__301.png" alt="Kibana lookup using the matching A13 event ID">
</p>

<p align="center"><strong>Figure 301. Kibana lookup using the matching A13 event ID.</strong></p>

The Kibana result retains the same event ID as the runner output and Wazuh alert, completing the cross-layer comparison for this event. This confirms the ingestion route for the matched record without implying that every raw line in the Manager archives was forwarded to Elasticsearch.

## Dashboard Review Set and Latency Panel

The recorded dashboard query covers 2 selected S6 review runs and returns 350 documents, consisting of 339 detections, 7 incidents, 3 verifications and 1 response. These counts describe the records produced by the selected runs while repeated detector observations within them should not be counted as independent experiments.

For the indexed delay field, the dashboard reports a p50 of approximately `833.24 ms` and a p95 of approximately `1,680.43 ms`. Because the 2 ingestion routes use different event-time bases, these values describe the selected field's distribution within this review set and should not be presented as a universal sensor-to-response latency. The [measurement notes](../evaluation/measurement-notes.md) explain the timing basis and its limitations.

If a query unexpectedly returns no results, check the data view, absolute time range, run and target filters and expected ingestion pipeline before concluding that the event is missing. Any later import used for follow-up inspection must remain identifiable as a review copy and must not be presented as evidence that the event was indexed in real time during the original run.

[Back to the project overview](../README.md).
