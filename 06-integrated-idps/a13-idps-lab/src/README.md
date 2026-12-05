# Source Inventory and Provenance

## Recovered and Reconstructed Files

The source collection distinguishes files recovered directly from the SOC backup from deployment wrappers and reference implementations reconstructed from the project guides.

| Path | Origin | Purpose |
|---|---|---|
| `runner/a13_run.py` | Byte-identical copy from the SOC backup | Normalization, window features, correlation, run evaluation and PF response policy |
| `runner/test_runner.py` | Byte-identical copy from the SOC backup | 24 fixture-based unit tests |
| `runner/a13-run` | Published deployment wrapper | Invokes the runner installed at `/opt/a13/scenarios/a13_run.py` |
| `dmz/web_lab.py` | Installation and execution guides, including the documented request-ID patch | Reference implementation of the web lab's safe and vulnerable profiles |
| `dmz/ssh_change.py` | Execution guide | Reference implementation of the impact logger and file-change helper |
| `windows/A13-Client.ps1` | Guide with request-ID and identity patches with the embedded password removed | Reference Windows test client with interactive lab-credential setup |
| `pfsense/a13-pf.sh` | Installation guide | Reference implementation of the restricted PF table and TTL helper |

The final 4 entries are **guide-derived reference files** rather than byte-identical exports recovered from the running DMZ, Windows or firewall systems. Their origins, transformations and hashes are recorded in [source-provenance.json](source-provenance.json), while the recovered SOC files match the supplied backup byte for byte. A shared version string alone does not establish that every historical run used that exact source hash.

These sources implement an educational lab with fixed addresses and defined contracts rather than a turnkey production IDS or a general-purpose attack framework. Follow the [deployment guide](../docs/deployment.md) and merge the [configuration fragments](../configs/README.md) into the existing configuration for each VM's role.

## Local Verification

From the project directory on Linux, use the following commands to run the recovered tests, check Python and shell syntax and regenerate the evaluation summary:

```bash
python3 -m unittest discover -s src/runner -p test_runner.py -v
python3 -m py_compile src/runner/a13_run.py src/runner/test_runner.py src/dmz/web_lab.py src/dmz/ssh_change.py
sh -n src/pfsense/a13-pf.sh
sh -n src/runner/a13-run
python3 evaluation/summarize.py
```

The recovered suite contains **24 tests** covering fixture normalization, sequence and control logic, policy decisions and runner behavior. Passing these fixture-based checks validates the tested cases without replacing verification in a live Wazuh, pfSense and ELK deployment.

## Windows Reference Client

Load `A13-Client.ps1` inside **Windows VM2** and configure the dedicated lab HTTP credentials interactively before entering the timed scenario window. Use the function names and parameters defined in the file, retain an explicit run ID for each test and keep the administration host separate from the endpoint generating the experiment traffic.

The password embedded in the original guide has been replaced with an interactive credential function but the client still passes credentials to curl through `-u`, so they may appear in process command lines captured by endpoint telemetry. Keep raw command-line logs and local credential scripts outside the public repository with the private SOC backup excluded for the same reason.

## Deliberate Boundaries

The web fixtures contain literal, harmless data that is not executed while the file-change helper operates only on the prepared lab paths. The runner restricts response operations to its fixed Windows source and bounded TTL values, whereas the PF helper accepts a wider USER-address range and must remain behind the runner and forced SSH command rather than providing an unrestricted remote shell.

The older `a13_engine.py` collect-only service shown in the setup evidence is separate from the recovered scenario runner and its missing source has not been reconstructed for this package. Its disabled response path must also remain distinct from the implementation used for the S6 response.

[Back to the project overview](../README.md).
