# Climate V1.0.0 — LAB acceptance

2026-12-14. Maintainer approved stable source promotion. This decision does not imply execution of every test.

| Case | Evidence |
|---|---|
| CL01 | Installation confirmed; zero-system case not separately demonstrated |
| CL02 | Two systems configured in Options Flow; 34 entities (17/system) |
| CL03 | Separate labelled zones confirmed; conflict exclusion not exercised |
| CL04 | Off and cooling observed; heating, idle and off transitions confirmed by operator |
| CL05–CL06 | Unknown action, unavailable recovery and mixed modes/actions not separately tested |
| CL07 | Dynamic thermal transitions confirmed; attribute-only event not isolated |
| CL08 | Newly added climate automatically recognized; removal, label rename/delete not separately tested |
| CL09–CL11 | Rename, removal/cleanup, restart and listener lifecycle not independently verified |
| CL12 | Coexistence with Lighting/Covers in Home Card accepted by operator; TTCE and absence of control calls not independently tested at runtime |
| CL13 | Home Card V0.2.4 installed and accepted; new climate recognized automatically |

Initial snapshot: two systems, one zone each, 100% availability, no conflicts. One off, one cooling. No customer identifiers included.

12 pure model unit tests are included, but not executed by this connector. HACS installation, CI, larger installations and remaining lifecycle cases are outstanding. Maintainer approved publishing despite these limitations. Use backups and LAB regression checks for future patch releases.
