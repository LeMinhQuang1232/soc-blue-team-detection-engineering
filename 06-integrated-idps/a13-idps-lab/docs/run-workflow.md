# Baseline and Run Workflow

The public runner is the recovered SOC source snapshot. Use a new Run ID for a new experiment. Replaying old evidence under a new label does not make it an independent live test.

## Before the Run

1. Record the policy profile, software/source versions, and chosen baseline.
2. Check clocks, Agent connections, service health, disk space, and stale PF entries.
3. Start the relevant DMZ capture/log collection and initialize the Windows client evidence directory.
4. Decide whether the run is calibration, validation, development, or test, and whether response is allowed.

Use `DEFAULT` for the normal HTTP/DNS policy. Only the designated Windows source receives temporary SSH access in `OBSERVE_SSH` or `CHAIN_OBSERVE`. These firewall profiles are different from the application's `safe`/`vulnerable` modes.

## Begin and Watch on SOC

The example is an alert-only S3 test; it does not enable containment:

```bash
R="S3_REVIEW_$(date -u +%Y%m%dT%H%M%SZ)"
sudo a13-run begin --run "$R" --scenario S3 --case S3-A1-A2 \
  --profile DEFAULT --focus S3 --purpose test --label attack \
  --baseline /opt/a13/scenarios/baseline-v1.json
sudo a13-run watch --run "$R" --seconds 900
```

Expected: `RUN_READY` from begin and a live watch in that SOC console. Use another SOC console for phase markers and end/confirmation. `watch` is intentionally a finite process, not a daemon that can be interrupted and resumed without checking state.

On Windows, load `C:\A13_LAB\A13-Client.ps1` and run `Start-A13Client` with the exact Run ID printed by SOC. Run only the scenario activity defined in its page.

## Phase, End, Confirm, and Evaluate

Record the attack phase before the relevant controlled action:

```bash
sudo a13-run phase --run "$R" --name ATTACK_START
```

After source activity and any required recovery have completed:

```bash
sudo a13-run end --run "$R"
sudo a13-run confirm --run "$R" --valid yes --note 'Behavior checked against source and client evidence.'
sudo a13-run evaluate --runs "$R"
```

Expected: saved `ground_truth.json`, `analysis.json`, and `evaluation.json`. Set `--valid yes` only after checking the intended behavior independently. A test generator that did not execute correctly is not a clean negative control.

## Baseline and Source Handling

`fit` combines calibration runs into a baseline candidate. Validate the candidate separately and use `freeze --file ... --note ...` before a test. The published baseline files are field-selected historical snapshots; do not overwrite them in place to make an old miss disappear.

The runner reads complete JSON lines from source marks. If a watch is interrupted, a source is copy-truncated, or telemetry becomes incomplete, preserve the run and record the error. Do not erase the attempt and report a later successful one as if it were the same execution.

## Evidence Folder

A run contains its metadata, ground truth, baseline, normalized evidence, analysis, evaluation, and any emitted detection/incident/response/verification records. Keep client logs and capture hashes associated with that Run ID. [Measurement notes](../evaluation/measurement-notes.md) explain why a missing optional response file is expected in an alert-only run.

[Back to the project overview](../README.md).
