# Source Inventory and Provenance

## Recovered and Reconstructed Files

| Path | Origin | Use |
|---|---|---|
| `runner/a13_run.py` | Byte-identical SOC backup snapshot | Normalization, window features, correlation, run evaluation and PF policy |
| `runner/test_runner.py` | Byte-identical SOC backup snapshot | 24 fixture-based unit tests |
| `runner/a13-run` | Published deployment wrapper | Calls the runner installed at `/opt/a13/scenarios/a13_run.py` |
| `dmz/web_lab.py` | Installation/execution guide with documented request-ID patch | Reference implementation of the safe/vulnerable web lab |
| `dmz/ssh_change.py` | Execution guide | Reference impact logger and file-change helper |
| `windows/A13-Client.ps1` | Guide plus request-ID/identity patches; password removed | Reference Windows test client, with interactive lab-credential setup |
| `pfsense/a13-pf.sh` | Installation guide | Reference restricted PF table/TTL helper |

The last four are **guide-derived reference files**, not recovered byte-identical exports from the running DMZ, Windows or firewall. [source-provenance.json](source-provenance.json) records origins, transformations and hashes. The SOC source snapshot is authentic to the supplied backup; its version string alone cannot prove its hash for every historical run.

The published sources are educational lab code with fixed addresses and contracts. They are not a turnkey production IDS or a broadly scoped attack framework. Read the [deployment guide](../docs/deployment.md) and merge the [configuration fragments](../configs/README.md) by role.

## Local Verification

On Linux, from the project directory:

```bash
python3 -m unittest discover -s src/runner -p test_runner.py -v
python3 -m py_compile src/runner/a13_run.py src/runner/test_runner.py src/dmz/web_lab.py src/dmz/ssh_change.py
sh -n src/pfsense/a13-pf.sh
sh -n src/runner/a13-run
python3 evaluation/summarize.py
```

The recovered suite has 24 tests. It covers fixture normalization, sequence and control logic, policy and runner behavior. Passing unit tests does not replace a live Wazuh/pfSense/ELK deployment test.

## Windows Reference Client

Load `A13-Client.ps1` in **Windows VM2**, then set the dedicated lab HTTP credentials interactively before entering the timed scenario window. Use the function names/parameters in the file; each test keeps an explicit run ID. The administration host is not the experiment source.

The embedded password from the original guide has been replaced by an interactive credential function. The lab client still invokes curl with `-u`; the resulting process command line may expose the credential in endpoint telemetry. Keep raw command-line logs and any local credential script outside the public repository. This is also why the private SOC backup is not included.

## Deliberate Boundaries

The web fixtures are literal harmless data and are not executed. The helper changes only the prepared lab paths. The runner's response layer permits only its fixed Windows source and bounded TTL, while the pfSense helper itself accepts a wider USER-address range; deploy it behind the runner and forced SSH command, not as an unrestricted remote shell.

The older `a13_engine.py` collect-only service shown in setup evidence is not the recovered scenario runner. The public package does not invent its missing source or present its disabled response path as the S6 response implementation.

[Back to the project overview](../README.md).
