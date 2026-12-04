# Sources and Further Reading

## Primary Project Resources

This documentation draws on the project description, the four-VM installation guide, the S1–S6 execution guide, the classified screenshot archive, the original topology diagram and the selected SOC evidence backup. The SOC backup was used to verify the saved run outcomes and recover the runner and its tests while the private archive itself remains outside the public repository.

The documentation brings these materials together with a corrected topology and a clear distinction between the legacy and runner pipelines while preserving negative outcomes and identifying screenshots collected during current-state checks or later reviews. The [source inventory](../src/README.md), [data provenance](../evaluation/data/source-provenance.json) and [screenshot manifest](../screenshots/manifest.json) describe the published materials and their origins.

## Supporting Technical References

The references below explain the technical mechanisms used in A13 while the experimental results come from the project's recorded runs and evidence. Since online documentation may describe newer software releases, interpret the lab using the versions and configurations recorded in the project.

- **[Wazuh: Elastic Stack integration](https://documentation.wazuh.com/current/integrations-guide/elastic-stack/index.html)** explains the collection and integration concepts relevant to connecting Wazuh with Elastic Stack while A13 uses its recorded `8.19.24` stack and the custom two-route configuration documented in this repository.

- **[Microsoft: Sysmon events](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events)** describes process-creation and network-connection events including the identifiers used to associate related observations through the Process GUID.

- **[Netgate: Firewall troubleshooting](https://docs.netgate.com/pfsense/en/latest/troubleshooting/firewall.html)** explains how firewall rules and existing connection states affect traffic providing the background needed to assess containment through rule matches, state handling, and fresh client connections.

- **[Suricata 7: Command-line options](https://docs.suricata.io/en/suricata-7.0.17/command-line-options.html)** documents offline PCAP processing with `-r` and checksum handling with `-k` which are relevant to interpreting the project's offline replay checks.

- **[OWASP: File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)** provides guidance on upload validation and explains why checks on filenames, declared content types and initial file bytes should be treated as separate controls rather than a complete assessment of file safety.

- **[Microsoft: PE format](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format)** describes the structure of Windows PE files and provides the background for understanding why an `MZ` prefix alone does not establish that a file is a valid executable.

[Back to the project overview](../README.md).
