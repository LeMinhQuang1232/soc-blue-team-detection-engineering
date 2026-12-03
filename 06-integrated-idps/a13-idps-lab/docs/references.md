# Sources and Reading

## Primary Project Resources

This publication is based on the supplied project description, four-VM installation guide, S1–S6 execution guide, classified screenshot archive, original draw.io topology, and the selected SOC evidence backup. The latter was read to verify run outcomes and recover the runner/tests; the private archive itself is not published.

The English pages consolidate those materials. They correct the topology, separate legacy and runner pipelines, preserve negative outcomes, and label current/later-review screenshots. The [source inventory](../src/README.md), [data provenance](../evaluation/data/source-provenance.json), and [screenshot manifest](../screenshots/manifest.json) document the public subset.

## Supporting Technical References

These references explain mechanisms; they do not supply this lab's experimental results. Current online instructions may describe newer software than the versions recorded in the project.

* [Wazuh: Elastic Stack integration](https://documentation.wazuh.com/current/integrations-guide/elastic-stack/index.html) — supported collection/integration concepts. A13 keeps its recorded 8.19.24 stack and custom two-route configuration.
* [Microsoft: Sysmon events](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events) — process creation, network connection and GUID-based correlation.
* [Netgate: firewall troubleshooting](https://docs.netgate.com/pfsense/en/latest/troubleshooting/firewall.html) — rule evaluation and existing-state considerations.
* [Suricata 7: command-line options](https://docs.suricata.io/en/suricata-7.0.17/command-line-options.html) — offline `-r` processing and checksum option `-k`.
* [OWASP: file-upload guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) — why filename, declared type and initial bytes are separate checks, not a full file-safety decision.
* [Microsoft: PE format](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format) — why an `MZ` prefix alone does not establish a valid executable.

[Back to the project overview](../README.md).
