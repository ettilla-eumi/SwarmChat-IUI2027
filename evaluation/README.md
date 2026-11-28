# IUI 2027 evaluation data — internal review draft

Paper 5078: A Deterministic Motion Grammar for Intent Verification in Multimodal Robot-Swarm Interfaces.

This is the data-only portion of the proposed paper-specific artifact, not a complete reproduction package or a public release.

## Contents

- `01_august_audit/recorded/`: selected original August 2026 offline evaluation files. All 12 files were checked byte-for-byte against the preserved August archives when preparing this package. The final ablation record comes from the separate 8 August archive.
- `01_august_audit/`: derived November audit and analysis outputs for the original evaluation, including the 180-trial ledger, 153-trial primary subset, 231 eligible terminal-event index, version-consistency table and statistical summaries. The original schedule is not itself a completion record.
- `02_regenerated/row_checks.json`: recorded comparison of selected deterministic fields against November regeneration; not a claim of byte-identical historical source or identical timings.
- `03_new_BT/`: separate November 27 supplementary experiment, including regenerated benchmark cases, canonical inputs, encoded representations, decisions, timing and worked examples. Not original August data.
- `SHA256SUMS.txt`: hashes of the supplied data files.

## Scope and limitations

The original recorded execution analyses use the latest eligible terminal record for each scheduled trial, with the primary paired analysis limited to 51 blocks where the three conditions share a recorded executor version. See the audit files. This upload does not include the underlying raw Gazebo logs, case-generation implementation, analysis scripts, or complete reproduction commands; these require separate review and inclusion or an explicit explanation of any unavailable materials before public release.

The original full workspace, current user-study implementation and historical full source files are deliberately not included in this data-only upload. The supplementary canonical inputs are regenerated rather than a recovered serialization of every original input. The results are bounded to the controlled benchmark and simulation described in the paper.

Internal supervisor review only. Public distribution, licensing and final inventory remain subject to approval.
