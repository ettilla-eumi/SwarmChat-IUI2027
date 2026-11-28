# Reproduction guide

**Artifact version:** v1.0 release candidate  
**Associated work:** A Deterministic Motion Grammar for Intent Verification in Multimodal Robot-Swarm Interfaces (ACM IUI 2027).

## Requirements and commands

Python 3.10 or later is required. The offline workflow uses the standard library; `psutil` is optional for process-level RSS measurement. ROS, Gazebo, external model services and live input devices are not required for this workflow.

Download or clone the repository, retaining the directory structure. From the repository root:

```sh
cd IUI5078
python3 verify_integrity.py
python3 run_iui.py --output-parent ./results
python3 recorded_analysis.py --output ./results/recorded_effects.json
```

To additionally regenerate the original three-condition profiling protocol:

```sh
python3 run_iui.py --output-parent ./results --repeat-original-cost
```

Each run creates a new dated output directory and ZIP. The recorded evaluation files are not overwritten. A successful run reports `COMPLETE`; an unsuccessful run retains diagnostic information. Absolute timings depend on hardware, Python version and system load.

## Artifact inventory

| Path | Function |
|---|---|
| `run_iui.py` | Offline reproduction entry point and deterministic output checks |
| `source/offline_v22.py` | Recovered offline normalisation, shared planning, representation adapters and case-generation/evaluation definitions |
| `source/offline_final_ablation.py` | Offline extract of the source preserved in the final August ablation archive |
| `comparison.py` | Supplementary four-condition comparison, BT+ reference guards, timing protocol and illustrative examples |
| `archive_audit.py` | Reconstruction of the recorded evaluation and execution ledger from archived telemetry |
| `paper_tables.py` | Recorded-data summaries, paired tests and Wilson intervals |
| `recorded_analysis.py` | Paired bootstrap effects and analysis of saved supplementary timing observations |
| `verify_integrity.py` and `SHA256SUMS.txt` | Integrity checks for the distributed files |
| `VALIDATION.json` | Validation of the extracted offline reproduction workflow |
| `common.py` | I/O, source-integrity verification and evaluation configuration |
| `archives/` | Recorded technical telemetry and archive-member checksums |
| `PROVENANCE.json` | Original and released hashes, extraction scope and documented log redactions |
| `../evaluation/` | Recorded evaluation tables and the separate November supplementary results |

The compressed telemetry is distributed as two sequential binary parts to accommodate web upload limits. The runner verifies and reassembles the parts in memory; manual extraction is unnecessary. The final ablation CSV is supplied separately, rather than redistributing the original archive containing the complete chatbot application.

## Case construction and labels

The benchmark generator crosses four task families, five base instructions per task, four ambiguity levels and five wording variants (400 cases). A0 and A1 are valid; A2 and A3 are invalid. A2 and A3 use task-specific wording templates and injected canonical evidence representing the declared challenges. Labels are design-derived, not independent human annotations. The final ablation uses an additional task–action challenge on the A1 design cells; these are invalid ablation cases (AB1 in the manuscript), distinct from valid benchmark A1. The final ablation labels therefore comprise 100 valid and 300 invalid cases. Historical identifiers in the recorded CSVs are preserved.

The original offline evaluation is compared by case identifiers and selected deterministic output fields. The supplementary comparison regenerates shared canonical intent and task plans, uses input hashes to check that the four representations receive the same inputs, and checks the original three methods against the historical benchmark outputs. The original CSV does not contain the complete serialized canonical inputs.

## Execution record selection

The audit selects only formal scheduled trial IDs with eligible terminal events (`task_success`, `partial_execution`, `task_failed`, `executor_error`). It selects the latest eligible record by timestamp for each ID, checks schedule agreement and recorded ten-robot Gazebo odometry evidence, and retains earlier eligible terminal events. The primary paired analysis includes complete task–environment–seed triplets with equal recorded executor version across all three conditions (51 blocks, 153 trials). The complete ledger includes all 180 selected trial records. The remaining nine blocks are retained for descriptive reporting rather than primary paired inference.

The original executor versions are not all available as authenticated source snapshots. Accordingly, the execution workflow reproduces analysis of the recorded telemetry, not independent execution of every historical robot trial.

## Analysis conventions

Binary paired outcomes use Cochran Q and exact McNemar tests; numeric paired outcomes use tied-rank Friedman tests and two-sided Wilcoxon normal approximations, dropping zero differences and averaging tied ranks. Pairwise tests use Holm adjustment within the specified family. Rates use Wilson 95% intervals. Original computational profiling aggregates repeated measurements to case medians for paired comparisons. The supplementary timing protocol interleaves the four methods within each repetition using seed 5078, uses five warmups and 30 measured repetitions per case, and measures encoding through the full verification decision. It excludes shared planning, allocation tracing, ROS and robot motion. The paired BT+ minus BT cost is calculated from 80 within-case median differences using 10,000 bootstrap resamples.

`recorded_analysis.py` recalculates supplementary timing from the saved November data and verifies its paired bootstrap estimate and interval. It also provides independently recalculated August bootstrap intervals using the documented seed; the exact original resampling seed is not established. These estimates do not replace the recorded manuscript results.

## Evidence and provenance

The released offline source is an extraction of recovered implementations, not the original application file byte-for-byte. The extracted evaluation method bodies are preserved; unrelated methods and GUI/ROS/live-speech components are omitted. The August V22 run manifest records a version identifier but no source-file hash. The final ablation source is preserved in its original private archive and the released extract derives from that source. All raw archive member paths are retained; two event logs have local home-directory paths redacted. Other member bytes are preserved. See `PROVENANCE.json` for the original and released hashes.

All conclusions are limited to the controlled task vocabulary, verification requirements and simulation configuration. The artifact does not include a human-participant evaluation or the complete SwarmChat application.
