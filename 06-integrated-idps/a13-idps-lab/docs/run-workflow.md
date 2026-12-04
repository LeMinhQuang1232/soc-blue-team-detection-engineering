# Baseline and Run Workflow

The public runner contains the recovered SOC source snapshot used to document the A13 workflow. Assign a unique Run ID to every new experiment so that its configuration, activity and evidence remain traceable and distinguish a new live execution from any replay or review of historical evidence.

## Before the Run

Complete the following preparation before starting a scenario:

1. Record the firewall policy profile, software and source versions and selected baseline.
2. Check time synchronization, Agent connections, service health, available disk space and any stale PF block entries.
3. Prepare the relevant DMZ capture and log collection together with the Windows client evidence directory.
4. Set the run purpose to calibration, validation, development or test4 and decide whether automated response is allowed.

Use `DEFAULT` for the normal HTTP/DNS policy or enable the controlled SSH exception for the designated Windows source when using `OBSERVE_SSH` or `CHAIN_OBSERVE`. These profiles control the firewall and runner behavior while the application’s `safe` and `vulnerable` modes determine its authorization behavior.

## Begin and Watch on SOC

The following example starts an alert-only S3 test with containment disabled:

```bash
R="S3_REVIEW_$(date -u +%Y%m%dT%H%M%SZ)"

sudo a13-run begin --run "$R" --scenario S3 --case S3-A1-A2 \
  --profile DEFAULT --focus S3 --purpose test --label attack \
  --baseline /opt/a13/scenarios/baseline-v1.json

sudo a13-run watch --run "$R" --seconds 900
```

The `begin` command should print `RUN_READY` after which the watch runs in that SOC console for the configured observation period. Keep this console open and use a second SOC console for phase markers and run completion, setting `R` there to the same Run ID.

The watch is a finite process whose state must be checked after any interruption rather than a background daemon that can be stopped and resumed without review.

On Windows, load `C:\A13_LAB\A13-Client.ps1` and call `Start-A13Client` with the exact Run ID printed by SOC. Once the watch is ready, execute the controlled activity described on the scenario page.

## Record Phases and Complete the Run

Record the attack phase immediately before the corresponding controlled action:

```bash
sudo a13-run phase --run "$R" --name ATTACK_START
```

Keep the watch running until the source activity and any required recovery checks are complete then request the end of the run:

```bash
sudo a13-run end --run "$R"
```

Wait for `WATCH_ENDED` in the watch console before confirming and evaluating the run. After checking the intended behavior against independent source and client evidence, record the confirmation and generate the evaluation:

```bash
sudo a13-run confirm --run "$R" --valid yes \
  --note 'Behavior checked against source and client evidence.'

sudo a13-run evaluate --runs "$R"
```

The completed evidence should include `ground_truth.json`, `analysis.json` and `evaluation.json`. Set `--valid yes` only when the intended activity has been verified because a generator that failed to execute does not provide a valid negative control.

## Baseline and Source Handling

Use `fit` to combine calibration runs into a baseline candidate, validate that candidate separately then freeze it with `freeze --file ... --note ...` before using it for a test. The published baseline files are historical snapshots selected from the lab evidence and should remain unchanged so that earlier results including missed detections can still be reproduced and explained.

The runner reads complete JSON lines from the recorded source marks. If the watch is interrupted, a source file is copy-truncated or telemetry becomes incomplete, preserve the affected run and document the error so that a later successful attempt remains identifiable as a separate execution.

## Evidence Folder

Each run keeps its metadata, ground truth, baseline, normalized evidence, analysis and evaluation along with any detection, incident, response or verification records produced during execution. Associate client logs and capture hashes with the same Run ID so that the activity can be followed across systems.

The [measurement notes](../evaluation/measurement-notes.md) explain which artifacts are expected for each run type, including why an alert-only run may have no optional response file.

[← Back to the project overview](../README.md)
