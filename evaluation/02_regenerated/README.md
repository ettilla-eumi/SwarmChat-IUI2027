# Deterministic reproduction checks

`row_checks.json` records the comparison of regenerated offline outputs with selected deterministic fields in the original August records. It identifies the record keys, compared columns and matched row counts for each evaluation.

| Evaluation | Matched records |
|---|---:|
| Specification coverage | 64 |
| Representation comparison | 1,200 |
| Structured mutation testing | 900 |
| Multimodal canonicalisation | 240 |
| Final ablation | 2,400 |
| Computational profiling (deterministic fields) | 7,200 |

These checks establish agreement for the listed fields only. Timing and memory measurements are not required to reproduce identically across runs. The historical benchmark records do not include every full serialized canonical input, and the August V22 manifest does not contain a source-file hash. Accordingly, matching output fields do not establish byte-identical historical source or input objects.

See the [reproduction guide](../../IUI5078/README.md) and [source provenance](../../IUI5078/PROVENANCE.json) for the offline workflow and source recovery details.
