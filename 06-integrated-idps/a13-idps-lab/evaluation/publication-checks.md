# Publication Checks

The publication was checked against the supplied files on December 3, 2026. These checks validate the package and recorded data; they do not represent a fresh live execution of S1–S6.

| Check | Result and scope |
|---|---|
| Recovered runner tests | 24/24 pass on Linux with fixture input |
| Python and shell sources | Python compile checks and `sh -n` pass; DMZ services were not started in the review workspace |
| Windows client | PowerShell syntax parse passes; no Windows traffic was generated in this review |
| Metrics | 18 selected rows recompute into nine focus/purpose/baseline groups; undefined denominators remain explicit |
| Screenshots | 331 public image hashes match their supplied source bytes; embedded figures have captions and attached analysis |
| Navigation | Relative Markdown/image targets resolve in the assembled repository or its existing Git tree |
| Mermaid | Three embedded diagrams parse with Mermaid 11.12.0; final GitHub rendering is performed by GitHub |
| English report | All six rendered DOCX/PDF pages inspected for layout and figure placement |
| Update script | Syntax parse and nine local-fixture checks pass on PowerShell 7.4.6/Linux; Windows PowerShell 5.1 execution is not claimed |
| Commit scope | Fixture commit contains only manifest-listed A13 files and four updated READMEs; unrelated files remain outside the commit |
| Failure handling | Altered README, corrupted payload, unexpected remote and unrelated staged files stop before copying payload files |

The package does not push to the user's GitHub account during this review. The supplied Windows workflow applies changes, lets the owner review them, and performs a normal commit/push only when those switches are explicitly invoked.

[Metrics](README.md) · [Source inventory](../src/README.md) · [Screenshot provenance](../screenshots/evidence-index.md)
