# Supplementary Behaviour Tree reference-guard evaluation

This directory contains the separate offline evaluation recorded on 27 November 2026. It compares the original three representation conditions with a fourth condition, Behaviour Tree with explicit reference guards (BT+). The 400 benchmark cases and their canonical intents and task plans are regenerated from the recovered implementation and shared across the four conditions. They are not a recovered serialization of every original August input.

## Data inventory

| File | Description |
|---|---|
| `cases.json` | Controlled benchmark cases and design-derived labels |
| `canonical_inputs.jsonl` | Regenerated canonical intents and task plans with input hashes |
| `representations.jsonl` | Encoded representations |
| `decisions.csv` | 1,600 verification decisions |
| `decision_summary.csv` | Decision counts by representation and ambiguity level |
| `guard_probes.json` | Targeted checks of reference-guard behaviour |
| `timings.csv` | 9,600 measured processing-time observations |
| `timing_summary.json` | Recorded timing summaries and paired bootstrap estimate |
| `run_metadata.json` | Run configuration and input provenance |
| `original_run_summary.json` | Preserved summary of the November run, including original script and source hashes |
| `worked_examples.json` | Scripted examples of unresolved pointing and voice–gesture agreement or conflict, with illustrative feedback |

## Interpretation

The timing protocol measures encoding through the verification decision for 80 matched cases with five warmups and 30 measured repetitions per case and representation. It excludes shared planning, allocation tracing, ROS and robot motion. These timings are distinct from the original August profiling measurements. The original run summary identifies the original November scripts and source files by hash; the distributed offline extracts and scripts are documented separately in the [provenance record](../../IUI5078/PROVENANCE.json).

The supplementary comparison tests the effect of explicit reference checking within a BT representation. It does not include a BT+ Gazebo execution study, mutation test, memory profile or human-participant evaluation. The worked examples illustrate verification rules and possible feedback, not observed participant behaviour.

See the [reproduction guide](../../IUI5078/README.md) for commands and analysis procedures.
