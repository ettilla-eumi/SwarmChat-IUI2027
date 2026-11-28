# Evaluation datasets and recorded results

**Associated publication:** *A Deterministic Motion Grammar for Intent Verification in Multimodal Robot-Swarm Interfaces* (ACM IUI 2027).

This directory contains the recorded datasets and derived analyses supporting the paper's controlled evaluation of deterministic intent verification. The original August 2026 experiments, deterministic reproduction checks and supplementary November 2026 comparison are maintained as distinct evidence sets.

## Data inventory

| Directory | Contents |
|---|---|
| [Original evaluation and execution analysis](01_august_audit/) | Recorded offline evaluations, formal trial schedule, terminal-record audit, execution ledger, primary paired subset and statistical summaries |
| [Deterministic reproduction checks](02_regenerated/) | Comparison of selected deterministic fields against the recorded August outputs |
| [Supplementary BT+ evaluation](03_new_BT/) | Benchmark cases, regenerated canonical inputs, encoded representations, verification decisions, guard probes, timings and illustrative examples |
| [SHA256SUMS.txt](SHA256SUMS.txt) | SHA-256 checksums of the distributed evaluation files |

For case construction, label assignment, analysis procedures and executable commands, see the [reproduction guide](../IUI5078/README.md). The [provenance record](../IUI5078/PROVENANCE.json) documents the source extracts and archived telemetry.

## Representation identifiers

| Identifier | Representation |
|---|---|
| C0 | Generic object |
| C1 | Behaviour Tree (BT) |
| C2 | Motion Grammar |
| C3 | Behaviour Tree with explicit reference guards (BT+; supplementary evaluation only) |

The benchmark labels are derived from the declared experimental design rather than independently annotated human intent. Benchmark A0 and A1 are valid, and A2 and A3 are invalid. The separate ablation challenge identified as AB1 in the manuscript corresponds to the invalid task–action case labelled A1 in the historical ablation records. The historical identifiers, event names and version strings are retained to support traceability.

## Execution analysis

The execution ledger selects the latest eligible terminal record for each of the 180 formal scheduled trial IDs. The primary paired analysis consists of 51 complete task–environment–seed blocks (153 trials) in which all three representations share the same recorded executor version within each block. All 180 selected records remain available for descriptive analysis. The schedule records intended trials, not observed completion. The [archived telemetry](../IUI5078/archives/) retains earlier and interrupted records; local home-directory paths in two archived event logs have been redacted as documented in the provenance record.

## Scope of reproducibility

The offline workflow regenerates evaluation cases and compares selected deterministic output fields against the historical records. The complete serialized August canonical inputs and authenticated source snapshots of every historical executor version are not available. Consequently, deterministic agreement does not establish byte-identical historical source or identical timing observations, and execution reproduction consists of reanalysis of recorded telemetry rather than independent rerunning of all historical robot trials.

The reported findings are limited to the declared task vocabulary, controlled benchmark and simulation configuration. The data do not represent a human-participant evaluation or evidence of live speech or gesture recognition performance.
