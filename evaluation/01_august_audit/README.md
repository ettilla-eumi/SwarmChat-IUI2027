# Original evaluation and recorded execution analysis

This directory distinguishes original August 2026 records from derived audit and statistical outputs. The original files under `recorded/` retain their recorded content, including historical run identifiers and executor version labels.

## Original offline records

| File | Description |
|---|---|
| `recorded/grammar_coverage_matrix.csv` | 64 specification-coverage cases |
| `recorded/representation_results.csv` | 1,200 representation outputs across 400 benchmark cases and three representations |
| `recorded/ablation_results.csv` | 2,400 outputs across six ablation configurations; final August 8 record |
| `recorded/fuzzing_results.csv` | 900 structured mutation-test records |
| `recorded/multimodal_equivalence.csv` | 240 controlled canonicalisation cases |
| `recorded/resource_profile.csv` | 7,200 original profiling measurements |
| `recorded/formal_gazebo_trial_schedule.csv` | 180 planned trial identifiers and configurations |
| `recorded/factor_matrix.csv` | Experimental factor design |
| `recorded/experiment_manifest.json` | Historical run metadata and expected record counts |
| `recorded/behaviour_tree_baseline_spec.json` | Historical BT baseline specification |
| `recorded/failure_taxonomy.json` | Verification outcome codes |
| `recorded/swarmchat_motion_grammar.ebnf` | Recorded grammar specification |

## Derived audit and analysis

| File | Description |
|---|---|
| `all_eligible_terminal_events.csv` | Index of 231 eligible terminal events, including earlier records |
| `gazebo_180_ledger.csv` | Latest eligible terminal record per formal trial ID (180 records) |
| `gazebo_153_primary.csv` | Primary paired subset of 51 version-consistent blocks (153 records) |
| `executor_blocks.csv` | Executor version comparison for the 60 task–environment–seed blocks |
| `execution_summary.csv` | Aggregated execution outcomes |
| `audit.json` | Audit metadata, original archive hashes and recorded result summaries |
| `historical_decisions.csv` | Original benchmark and ablation decision summaries |
| `omnibus_tests.csv` | Omnibus statistical tests |
| `paired_tests.csv` | Pairwise comparisons and Holm-adjusted p-values |
| `rates_and_intervals.csv` | Rates and Wilson confidence intervals |
| `table7_profile.csv` | Original computational profiling summaries |

The execution analysis is based on recorded terminal events rather than the planned schedule. Historical version names and labels are identifiers, not independent claims of safety, validity or source-code identity. The version-consistency criterion applies within each paired block, not across all experiments. See the [reproduction guide](../../IUI5078/README.md) for the selection criteria and analysis procedures.
