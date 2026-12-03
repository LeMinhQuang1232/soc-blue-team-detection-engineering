# Kibana Investigation and Event Comparison

Kibana reads the Elasticsearch `a13-events-*` indexes used by the A13 Logstash pipelines. It is the historical investigation interface for these scenarios. Native Wazuh Dashboard reads a different indexer and must not be treated as the same data store.

## Start with a Run

Use the `A13 events` data view and an **absolute** time range covering the saved run. Browser display uses UTC+07:00 in these screenshots; the run artifacts also preserve UTC. Do not shift timestamps manually and then apply the browser offset again.

```kql
run_id : "S6_A1_REDO4_20261125T141419Z"
```

Add the kind and target when checking a specific outcome:

```kql
run_id : "S6_A1_REDO4_20261125T141419Z"
and a13_kind : "incident"
and target_type : "S6"
```

Then inspect `incident_id`, `event_id`, `constituent_event_ids`, `detail.stages`, and response/verification records. These fields have different meanings; Wazuh's `id` is not the A13 event ID or the Elasticsearch `_id`.


![Expanded positive campaign document in Kibana](../screenshots/10-kibana/A13-KIB-03__expanded-s6-incident-b__273.png)

**Figure 273. Expanded positive campaign document in Kibana.**

The expanded document allows the analyst to inspect the incident’s run, target and constituent references instead of relying only on a dashboard count. Cross-check these fields against the saved run artifacts before assigning a scenario result.

## Compare the Negative Target

```kql
run_id : "S6_N4_SYNCED_20261126T093425Z"
and a13_kind : "incident"
and target_type : "S6"
```

An empty result for that query is expected for the selected S6 TN. Remove the target filter to examine component incidents. An empty campaign query does not mean that no traffic or no other detections existed.

## Follow One Custom Detection Across Layers

For the recorded DNS_POLICY example, A13 emitted event ID:

`21e549d3867a9c3ee7201652d13cc58f60c3208f952876decfc4ee1a5b5c57c6`

The emitted timestamp is November 25 at 14:15:28.973684Z. The Manager alert timestamp is 14:15:29.636Z, with Wazuh ID `1795616129.335006` and rule `110101`. The indexed document retains the same A13 event ID. This is a custom detector observation, not the later S6 campaign incident.


![Wazuh alert wrapper around the custom DNS_POLICY event](../screenshots/10-kibana/A13-KIB-08__original-wazuh-alert-output__300.png)

**Figure 300. Wazuh alert wrapper around the custom DNS_POLICY event.**

The wrapper shows that Manager recognized the custom detector record and assigned its rule and receipt timestamp. The original A13 event ID supplies the cross-layer link; timestamps alone would be a weaker match.


![Kibana lookup of the same A13 event ID](../screenshots/10-kibana/A13-KIB-08__matching-event-discover-query__301.png)

**Figure 301. Kibana lookup of the same A13 event ID.**

The retained ID connects the indexed event with the emitted custom record and Wazuh alert. This comparison validates this route for this event, without implying that every raw Manager archive line was forwarded to Elasticsearch.

## Dashboard Cohort and Latency Panel

The two selected S6 review runs yield 350 documents: 339 detections, seven incidents, three verifications, and one response in the recorded query. Repeated detector observations are not independent experiments.

The dashboard reports approximately 833.24 ms p50 and 1,680.43 ms p95 for its indexed delay field. Because the two routes use different event-time bases, these are the selected field's distribution, not a universal sensor-to-response latency. See [measurement notes](../evaluation/measurement-notes.md).

If the result is empty, check data view, absolute dates, run/target filters, and the expected pipeline. Do not reimport an event merely to make a missing query look like historical real-time coverage.

[Back to the project overview](../README.md).
