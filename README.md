<div align="center">

# SwarmChat

### Deterministic Motion Grammar for Intent Verification

**Intelligent Multimodal Human–Swarm Interaction**

---

### A Deterministic Motion Grammar for Intent Verification in Multimodal Robot-Swarm Interfaces

**Ettilla Mohiuddin Eumi** · Roland Goecke · Nadine Marcus · Hussein Abbass

**UNSW | ACM IUI 2027 | Helsinki, Finland**

![Research](https://img.shields.io/badge/Research-Human--Swarm%20Interaction-203864?style=for-the-badge)
![Framework](https://img.shields.io/badge/Framework-SwarmChat-00897B?style=for-the-badge)
![Verification](https://img.shields.io/badge/Verification-Deterministic-6554C0?style=for-the-badge)
![Artifact](https://img.shields.io/badge/Artifact-v1.0%20Release%20Candidate-203864?style=for-the-badge)

[![DOI](https://img.shields.io/badge/DOI-10.1145%2F3817122.3872938-003B71?style=for-the-badge)](https://doi.org/10.1145/3817122.3872938)

[Overview](#research-overview) •
[Architecture](#conceptual-architecture) •
[Evaluation](#experimental-evaluation) •
[Results](#experimental-results) •
[Artifact](#research-artifact) •
[Reproduction](#reproduction) •
[Publications](#current-publication) •
[Citation](#citation)

</div>

---

## Research Overview

SwarmChat is an ongoing research framework investigating
intelligent multimodal interaction between humans and
robotic swarms.

Flexible multimodal interaction allows humans to communicate
task intentions through text, speech, gestures and direct
interface controls. However, interpreted instructions may
remain incomplete, inconsistent or unresolved before
downstream autonomy acts.

This work introduces a deterministic, modality-interoperable
Motion Grammar as an explicit intent-verification layer for
multimodal robot-swarm interfaces.

The proposed approach verifies interpreted task specifications
before forwarding them to downstream autonomy, separating
intent verification from planning, reactive action selection
and robot execution.

The Motion Grammar combines an explicit command
representation with deterministic validation rules covering
required information, task–action consistency, completion
semantics, unresolved references, cross-field consistency
and declared static operational constraints.

The approach complements Behaviour Trees and downstream
autonomy rather than replacing their reactive execution
responsibilities.

### Research Objectives

- Explicit representation of execution-relevant task information.
- Deterministic verification of interpreted multimodal intent.
- Identification of incomplete, inconsistent and unresolved instructions.
- Reason-coded verification outcomes.
- Fail-closed forwarding decisions.
- Compatibility with shared downstream autonomy.
- Lightweight computational processing.

---

## Conceptual Architecture

The conceptual architecture separates flexible human
interaction from deterministic intent verification
and downstream robot autonomy.

![Conceptual SwarmChat architecture: multimodal inputs, shared canonical intent and task plan, Motion Grammar verification, and pass or reject pathways.](swarmchat-architecture.png)

*Conceptual illustration of the intent-verification
responsibility investigated in this paper.*

### Controlled Experimental Architecture

In the controlled evaluation, canonicalisation and
deterministic task planning are shared across the generic
object, Behaviour Tree and Motion Grammar representations.

Each representation receives the same canonical task
plan. Commands satisfying the corresponding verification
requirements may proceed to the common downstream
autonomy stack.

The supplementary Behaviour Tree condition (BT+) adds
explicit reference-resolution checks to investigate whether
the observed verification difference is attributable to
reference checking rather than the representation
formalism alone.

This experimental placement isolates representation-specific
intent verification from differences in planning and
execution. It does not prescribe a single architecture
for deployed robotic systems.

---

## Research Focus

| Component | Research responsibility |
|---|---|
| Multimodal interaction | Communication through multiple supported input channels |
| Canonicalisation | Mapping controlled inputs into canonical intent |
| Shared deterministic planner | Generating a common ordered task plan |
| Motion Grammar | Explicit task representation and deterministic verification |
| Verification decision | Forwarding only when required checks succeed |
| Reason-coded outcomes | Identification of verification failures |
| Downstream autonomy | Reactive action selection and robot execution |

### Motion Grammar Specification

A serialised Motion Grammar command begins with the
fixed prefix `SC|` and contains ten fields.

| Field | Responsibility |
|---|---|
| Task | Identifies the requested task family |
| Group | Specifies the assigned robot identifiers |
| Action | Defines the plan-entry action |
| Waypoints | Represents execution-relevant spatial references |
| Speed | Specifies the bounded requested linear speed |
| Duration | Specifies the positive temporal bound |
| Until | Defines the task-level completion condition |
| Mode | Identifies the execution context |
| Constraints | Declares static operational requirements |
| Plan | Contains the ordered action stages |

Verification evaluates intent-level resolution,
syntactic validity, required-field completeness,
cross-field and plan consistency, and declared static
operational requirements.

A command is forwarded to downstream autonomy only
when all required verification checks succeed.

Failed verification produces a reason-coded outcome
and blocks command forwarding.

The validation rules do not constitute contextual
hazard assessment or physical-system safety
certification.

---

## Evaluated Tasks

The controlled evaluation considers four bounded
robot-swarm task families.

| Task | Ordered action stages | Task-level completion |
|---|---|---|
| Navigate | MoveRoute → Deliver → Hold | DestinationReached |
| Patrol | Patrol → Monitor → Return | PatrolComplete |
| Search | Allocate → Search → Detect → Report | VictimReported |
| Rescue | Search → Rally → Secure → Return | RescueComplete |

### Simulation Environments

| Open Field | City Park | Wall Maze |
|:---:|:---:|:---:|
| Feasible | Moderate | Hard |

The execution evaluation uses ten virtual
differential-drive robots in ROS/Gazebo simulation.

### Execution Configuration

| Parameter | Configuration |
|---|---|
| Robot team | 10 virtual robots |
| Robot group | All |
| Task families | Navigate, Patrol, Search and Rescue |
| Simulation environments | Open Field, City Park and Wall Maze |
| Seeds | 101–105 |
| Requested linear speed | 0.40 m/s |
| Trial duration bound | 120 seconds |
| Execution input | Direct UI control |
| Downstream execution | Shared robot-execution stack |

---

## Experimental Evaluation

<div align="center">

![Benchmark](https://img.shields.io/badge/Benchmark-400%20Cases-203864?style=for-the-badge)
![Execution](https://img.shields.io/badge/Execution-180%20Trials-00897B?style=for-the-badge)
![Robots](https://img.shields.io/badge/Simulation-10%20Robots-6554C0?style=for-the-badge)

</div>

### Original Evaluation

The original evaluation consists of three studies,
each investigating a distinct research question.

| Study | Research objective |
|---|---|
| Study 1 — Effectiveness and robustness | Evaluate intent-verification decisions and individual verification components |
| Study 2 — Execution grounding | Examine compatibility with the shared downstream executor |
| Study 3 — Computational efficiency | Measure representation-specific processing, memory and structural costs |

### Evaluation Scale

| Evaluation component | Recorded scale |
|---|---:|
| Specification coverage | 64 cases |
| Factorial intent benchmark | 400 cases |
| Original representation comparison | 1,200 outputs |
| Component ablation | 2,400 outputs |
| Grammar-aware mutation testing | 900 records |
| Multimodal canonicalisation | 240 cases |
| Ten-robot Gazebo execution | 180 trials |
| Original computational profiling | 7,200 measurements |

### Controlled Intent Benchmark

The factorial benchmark crosses four task families,
five base instructions per task, four ambiguity levels
and five wording variants.

| Level | Interpretation | Gold label |
|---|---|---|
| A0 | Fully specified intent | Valid |
| A1 | Recoverable omission | Valid |
| A2 | Unresolved or referentially ambiguous intent | Invalid |
| A3 | Operationally invalid or contradictory intent | Invalid |

The benchmark contains 200 valid and 200 invalid cases.

Gold labels are derived from the declared verification
requirements rather than observed representation
decisions or independent human annotations.

Some A2 and A3 formulations repeat wording. The benchmark
therefore evaluates controlled requirement conformance
rather than naturally occurring linguistic ambiguity.

### Supplementary BT+ Evaluation

A supplementary Behaviour Tree condition with explicit
reference-resolution checks (BT+) examines whether the
observed verification difference is attributable to
reference checking rather than the representation
formalism alone.

The supplementary evaluation uses the controlled
400-case benchmark and shared regenerated canonical
inputs across four representation conditions.

| Evaluation component | Recorded scale |
|---|---:|
| Benchmark cases | 400 |
| Representation conditions | 4 |
| Verification decisions | 1,600 |
| Processing-time measurements | 9,600 |

The supplementary evaluation is maintained separately
from the original experimental records.

BT+ is evaluated through the supplementary offline
benchmark and profiling protocol. It is not an additional
condition in the original 180-trial Gazebo execution study.

---

## Experimental Results

### Study 1 — Intent Verification

The original comparison evaluates three representations
using the same canonical task plan.

| Representation | Decision accuracy | Valid acceptance | Invalid rejection | Invalid false acceptance |
|---|---:|---:|---:|---:|
| Generic object | 50% | 100% | 0% | 100% |
| Behaviour Tree | 75% | 100% | 50% | 50% |
| Motion Grammar | 100% | 100% | 100% | 0% |

All three original representations accepted every
valid benchmark case.

The additional verification benefit of Motion Grammar
over the original Behaviour Tree was concentrated in
unresolved reference semantics.

The original Behaviour Tree and Motion Grammar both
rejected all tested A3 operationally invalid or
contradictory benchmark cases.

Invalid rejection and invalid false-acceptance rates
are conditional on the 200 invalid benchmark cases.

### Supplementary Baseline Comparison

| Representation | Correct decisions | Decision accuracy |
|---|---:|---:|
| Generic object | 200/400 | 50% |
| Behaviour Tree | 300/400 | 75% |
| Motion Grammar | 400/400 | 100% |
| Behaviour Tree with explicit reference checks (BT+) | 400/400 | 100% |

The supplementary comparison demonstrates that
explicit reference checking can also address unresolved
intent within a Behaviour Tree representation.

The observed verification benefit is therefore
attributed to the implemented verification mechanisms
rather than a capability exclusive to the Motion
Grammar formalism.

These findings are bounded to the declared controlled
benchmark and do not establish performance for arbitrary
natural-language instructions or physical deployment.

### Component Ablation

The component-targeted ablation examines the contribution
of individual verification mechanisms.

| Variant | Decision accuracy | Invalid false acceptance | Valid verification pass |
|---|---:|---:|---:|
| Full Motion Grammar | 100% | 0% | 100% |
| No semantic/reference validation | 50.0% | 66.7% | 100% |
| No task–action check | 75.0% | 33.3% | 100% |
| No static operational checks | 75.0% | 33.3% | 100% |
| No verification-to-autonomy decision | 25.0% | 100% | 100% |
| No Until field | 75.0% | 0% | 0% |

The evaluation contains 400 component-targeted cases
across six grammar variants, producing 2,400 outputs.

The ablation distinguishes the following case categories:

| Category | Description |
|---|---|
| AB0 | Valid control |
| AB1 | Task–action inconsistency |
| AB2 | Unresolved reference or ambiguity |
| AB3 | Static operational challenge |

Invalid false acceptance is conditional on the 300
invalid challenges. Valid verification pass is
conditional on the 100 valid controls.

The ablation results identify the roles of semantic
and reference validation, task–action compatibility,
static operational checks, completion semantics and
the final verification-to-autonomy decision.

### Grammar-Aware Mutation Testing

| Representation | Mutation detection | False acceptance | Crashes |
|---|---:|---:|---:|
| Generic object | 16.7% | 83.3% | 0 |
| Behaviour Tree | 100% | 0% | 0 |
| Motion Grammar | 100% | 0% | 0 |

Twenty-five valid seed plans are evaluated under
12 mutation families across three representations,
producing 900 mutation records.

The original Behaviour Tree and Motion Grammar both
detect all tested structured mutations. This robustness
is not exclusive to Motion Grammar.

### Multimodal Canonicalisation

| Controlled input channel | Cases satisfying evaluated criteria |
|---|---:|
| Text | 60/60 |
| Voice transcript | 60/60 |
| Gesture tokens | 60/60 |
| Direct UI controls | 60/60 |
| **Total** | **240/240** |

All 240 controlled cases satisfy the predefined
canonicalisation criteria:

- Task agreement.
- Robot-group agreement.
- Non-empty waypoint availability.
- Absence of normalisation errors.

This result supports consistent canonicalisation on
the evaluated criteria. It does not establish exact
agreement across every Motion Grammar field or measure
live speech and gesture recognition performance.

---

### Study 2 — Execution Grounding

The execution study examines whether valid task plans
remain compatible with a shared ten-robot ROS/Gazebo
execution stack.

The complete evaluation contains 180 scheduled trials
across four task families, three environments, five
seeds and three representation conditions.

The primary paired analysis uses 51 version-consistent
task–environment–seed blocks, corresponding to 153 trials.

#### Primary Paired Analysis

| Representation | Full-trial success | Robot completion | Collision events |
|---|---:|---:|---:|
| Generic object | 30/51 (58.8%) | 370/510 (72.5%) | 71 |
| Behaviour Tree | 32/51 (62.7%) | 390/510 (76.5%) | 47 |
| Motion Grammar | 32/51 (62.7%) | 409/510 (80.2%) | 41 |

No statistically significant difference in full-trial
success was detected across the three representations
(p = .670).

Motion Grammar recorded higher robot-level completion
and fewer collision events than the generic object
in the version-consistent paired analysis.

No statistically significant differences were detected
between Motion Grammar and Behaviour Tree on the reported
aggregate execution measures.

#### Complete Descriptive Execution Ledger

The complete 180-trial ledger is retained for
descriptive reporting.

| Representation | Full-trial success | Robot completion | Collision events |
|---|---:|---:|---:|
| Generic object | 33/60 (55.0%) | 408/600 (68.0%) | 80 |
| Behaviour Tree | 37/60 (61.7%) | 454/600 (75.7%) | 51 |
| Motion Grammar | 35/60 (58.3%) | 462/600 (77.0%) | 46 |

The primary paired analysis and complete descriptive
ledger are reported separately because not all
task–environment–seed blocks share the same recorded
executor version across representation conditions.

All formal execution commands are valid. The execution
study therefore examines compatibility with the common
downstream autonomy stack rather than the execution
benefit of rejecting invalid intent.

These findings support execution compatibility rather
than superiority over Behaviour Tree or equivalence
between representations.

---

### Study 3 — Computational Efficiency

The original computational evaluation uses 80 stratified
cases, three representations and 30 measured repetitions
per case and representation.

| Representation | Median processing time | p95 processing time | Median peak Python allocation |
|---|---:|---:|---:|
| Generic object | 0.980 ms | 2.538 ms | 7.70 KB |
| Behaviour Tree | 1.171 ms | 2.909 ms | 15.90 KB |
| Motion Grammar | 1.153 ms | 2.872 ms | 7.15 KB |

### Representation Structure

| Representation | Median serialised bytes | Median node count |
|---|---:|---:|
| Generic object | 668.5 | 9.5 |
| Behaviour Tree | 559.5 | 6.5 |
| Motion Grammar | 581.5 | 13.5 |

Motion Grammar adds a paired case-level median
representation processing cost of 0.172 ms relative
to the generic object.

No statistically significant paired case-level timing
difference was detected between Motion Grammar and
the original Behaviour Tree (p = .214).

#### Supplementary BT+ Profiling

| Representation | Supplementary median processing time |
|---|---:|
| Generic object | 0.292 ms |
| Behaviour Tree | 0.359 ms |
| Motion Grammar | 0.494 ms |
| BT+ | 0.692 ms |

In the separate supplementary profiling evaluation,
BT+ adds a paired case-level median processing cost
of 0.331 ms relative to the original Behaviour Tree
condition measured within the same supplementary
protocol.

The paired bootstrap 95% confidence interval for
this difference is 0.318–0.357 ms.

The original and supplementary profiling measurements
are interpreted separately because they arise from
different profiling runs and protocols.

Absolute timing measurements depend on the execution
environment.

---

## Research Boundaries

The evaluation investigates deterministic intent
verification within a declared four-task vocabulary
and controlled simulation configuration.

All multimodal inputs used in the reported evaluation
are controlled technical cases. No human-participant
data were collected.

The reported evaluation does not establish:

- Verification accuracy for arbitrary human instructions.
- Live speech or gesture recognition performance.
- Complete equivalence across all canonical intent fields.
- Human trust, cognitive load or interaction preference.
- Contextual hazard assessment.
- Physical-system safety certification.
- Execution superiority over Behaviour Tree.
- Generalisation beyond the declared evaluation conditions.

The Motion Grammar is intended as a dedicated
intent-verification layer that complements planning,
Behaviour Trees and downstream control.

Physical deployment additionally requires system-level
safety engineering, verified action primitives,
communication integrity, authentication, human override
and hardware validation.

Human evaluation and broader deployment validation
represent distinct directions for subsequent research.

---

## Research Artifact

This paper-specific artifact contains evaluation
datasets, recorded experimental results, archived
simulation telemetry, offline case-generation and
verification implementations, and reproduction and
analysis scripts.

The original August evaluation, deterministic
regeneration checks and November supplementary
BT+ evaluation are maintained separately.

### Artifact Inventory

| Resource | Description |
|---|---|
| [Evaluation datasets and records](evaluation/) | Data inventory and experimental records |
| [Original August evaluation](evaluation/01_august_audit/) | Original offline results, execution ledger and statistical summaries |
| [Deterministic regeneration](evaluation/02_regenerated/) | Comparison of selected historical and regenerated output fields |
| [Supplementary BT+ evaluation](evaluation/03_new_BT/) | Cases, canonical inputs, decisions, timing measurements and worked examples |
| [Reproduction guide](IUI5078/README.md) | Requirements, commands, case construction and analysis procedures |
| [Offline implementation](IUI5078/source/) | Recovered case-generation and verification implementations and final ablation extract |
| [Archived simulation telemetry](IUI5078/archives/) | Recorded technical logs and archive-member checksums |
| [Source and archive provenance](IUI5078/PROVENANCE.json) | Source extraction, hashes and documented log redactions |
| [Validation report](IUI5078/VALIDATION.json) | Validation of the extracted offline reproduction workflow |
| [File integrity manifest](IUI5078/SHA256SUMS.txt) | Checksums for the reproduction materials |
| [Evaluation integrity manifest](evaluation/SHA256SUMS.txt) | Checksums for the evaluation materials |

### Repository Organisation

```text
SwarmChat-IUI2027/
├── evaluation/
│   ├── 01_august_audit/
│   ├── 02_regenerated/
│   ├── 03_new_BT/
│   └── SHA256SUMS.txt
├── IUI5078/
│   ├── source/
│   ├── archives/
│   ├── archive_audit.py
│   ├── paper_tables.py
│   ├── comparison.py
│   ├── common.py
│   ├── recorded_analysis.py
│   ├── run_iui.py
│   ├── verify_integrity.py
│   ├── PROVENANCE.json
│   ├── VALIDATION.json
│   ├── SHA256SUMS.txt
│   └── README.md
└── README.md
```

The structure above highlights the principal
evaluation and reproduction components.

---

## Reproduction

### Requirements

Python 3.10 or later is required.

The offline workflow uses the Python standard library.
`psutil` is optional for process-level resident-set-size
(RSS) measurement.

ROS, Gazebo, external model services and live input
devices are not required for this offline reproduction
workflow.

### Step 1 — Obtain the Repository

```bash
git clone https://github.com/ettilla-eumi/SwarmChat-IUI2027.git
cd SwarmChat-IUI2027
```

Alternatively, download the repository ZIP and
retain its original directory structure.

### Step 2 — Verify Artifact Integrity

```bash
cd IUI5078
python3 verify_integrity.py
```

### Step 3 — Run the Offline Reproduction Workflow

```bash
python3 run_iui.py --output-parent ./results
```

### Step 4 — Reanalyse Recorded Experimental Results

```bash
python3 recorded_analysis.py \
  --output ./results/recorded_effects.json
```

### Step 5 — Optional Original Profiling Regeneration

To additionally regenerate the original three-condition
profiling protocol:

```bash
python3 run_iui.py \
  --output-parent ./results \
  --repeat-original-cost
```

The runner creates a separate dated results directory
and ZIP without overwriting the recorded evaluation
files.

The two sequential telemetry archive parts are
reassembled by the runner; manual extraction is
unnecessary.

New computational timing measurements may differ
from the historical recorded measurements depending
on the execution environment.

See the [reproduction guide](IUI5078/README.md)
for detailed procedures.

---

## Evaluation Procedures and Provenance

### Benchmark Construction

The 400-case benchmark crosses four task families,
five base instructions per task, four ambiguity levels
and five wording variants.

Gold labels follow the declared verification
requirements:

- A0 and A1 are valid.
- A2 and A3 are invalid.

Gold labels are design-derived rather than
independent human annotations.

The historical ablation label A1 corresponds to the
AB1 task–action challenge in the manuscript and is
distinct from the valid benchmark A1 condition.

### Execution Audit

The execution audit selects the latest eligible terminal
record for each formal scheduled trial ID, checks the
schedule and ten-robot odometry evidence, and retains
earlier eligible records.

Explicitly pilot-labelled records are excluded from
the formal terminal-record selection.

Primary paired analyses use the 51 complete
task–environment–seed blocks with matching recorded
executor versions across conditions (153 trials).

The complete 180-trial ledger is retained for
descriptive reporting.

Preliminary and interrupted attempts are preserved
in the underlying operational archive.

### Source Provenance

The released offline implementations are extracts
of recovered source, not byte-identical copies of
the complete historical application.

The historical V22 manifest lacks a source-file hash,
and the historical benchmark records do not contain
every serialised canonical input.

Matching regenerated deterministic output fields
does not establish byte-identical historical inputs.

Regenerated deterministic fields are therefore
distinguished from original recorded data and newly
measured timing values.

### Recorded and Regenerated Evidence

| Evidence category | Interpretation |
|---|---|
| Original recorded results | Historical experimental evidence |
| Regenerated deterministic outputs | Comparison and verification of selected output fields |
| Supplementary BT+ results | Separate controlled baseline extension |
| Newly measured timings | Environment-dependent computational measurements |
| Recorded Gazebo analysis | Reanalysis of archived simulation telemetry |

The historical August bootstrap seed is unknown.
Recalculated confidence intervals remain separate
from historical recorded intervals.

Local paths in two archived logs were redacted;
experimental values remain unchanged.

### Reproduction Scope

Reproduction of recorded Gazebo analyses does not
constitute independent rerunning of the historical
simulations.

Authenticated source snapshots of all historical
executor versions are unavailable.

The complete operator interface, robot controller
and subsequent SwarmChat developments are outside
the scope of this paper-specific artifact.

See the [reproduction guide](IUI5078/README.md) and
[provenance documentation](IUI5078/PROVENANCE.json)
for the extraction scope, validation procedures and
documented redactions.

**Artifact version:** v1.0 release candidate.

A persistent archive identifier has not yet been
assigned to the research artifact.

---

## Current Publication

<div align="center">

![Conference](https://img.shields.io/badge/ACM-IUI%202027-203864?style=for-the-badge)
![Location](https://img.shields.io/badge/Helsinki-Finland-00897B?style=for-the-badge)

</div>

### A Deterministic Motion Grammar for Intent Verification in Multimodal Robot-Swarm Interfaces

**Ettilla Mohiuddin Eumi**, Roland Goecke,
Nadine Marcus, and Hussein Abbass.

32nd International Conference on Intelligent
User Interfaces (ACM IUI 2027).

8–11 February 2027 · Helsinki, Finland.

Association for Computing Machinery (ACM),
New York, NY, USA.

**Publication status:** Camera-ready manuscript submitted;
conference proceedings publication pending.

**Paper DOI:** [10.1145/3817122.3872938](https://doi.org/10.1145/3817122.3872938)

[![Conference Website](https://img.shields.io/badge/Conference-ACM%20IUI%202027-203864?style=for-the-badge)](https://iui.acm.org/2027/)
[![Paper DOI](https://img.shields.io/badge/Paper-DOI-003B71?style=for-the-badge)](https://doi.org/10.1145/3817122.3872938)

---

## Research Evolution and Previous Publication

SwarmChat represents an ongoing research initiative
in intelligent multimodal human–swarm interaction.

The research progresses from context-aware
multimodal communication towards explicit,
deterministic verification of interpreted task
intent before downstream autonomy.

![SwarmChat research progression from ICSI 2025 context-aware multimodal interaction to IUI 2027 deterministic intent verification.](swarmchat-research-evolution.png)

### Previous Publication — ICSI 2025

**SwarmChat: An LLM-Based, Context-Aware Multimodal
Interaction System for Robotic Swarms**

**Ettilla Mohiuddin Eumi**, Hussein Abbass,
and Nadine Marcus.

International Conference on Swarm Intelligence
(ICSI 2025).

Springer, 2026 · Lecture Notes in Computer Science
· Volume 16011 · pp. 181–192.

**DOI:** [10.1007/978-981-95-0982-9_15](https://doi.org/10.1007/978-981-95-0982-9_15)

🏆 **Best Student Paper Award — ICSI 2025**

[![Springer](https://img.shields.io/badge/Springer-Publication-003B71?style=for-the-badge)](https://doi.org/10.1007/978-981-95-0982-9_15)
[![arXiv](https://img.shields.io/badge/arXiv-2509.16920-B31B1B?style=for-the-badge)](https://arxiv.org/abs/2509.16920)

The earlier SwarmChat research introduces an LLM-based,
context-aware multimodal interaction system supporting
flexible communication between humans and robotic swarms.

The present work investigates deterministic intent
verification as a distinct computational responsibility
within the broader research direction.

### Research Continuity

| Research dimension | ICSI 2025 | IUI 2027 |
|---|---|---|
| Research framework | SwarmChat | SwarmChat Motion Grammar |
| Primary focus | Context-aware multimodal interaction | Deterministic intent verification |
| Research contribution | LLM-based interaction system | Explicit verification specification and controlled evaluation |
| Architectural responsibility | Human–swarm communication | Interface–autonomy hand-off |
| Research direction | Flexible command communication | Complete, consistent and resolved task specifications |

This repository is dedicated to the research
evaluation reported in the IUI 2027 manuscript.

---

## Citation

If you reference this research or its accompanying
evaluation artifact, please cite the corresponding
publication.

### ACM Reference Format

Ettilla Mohiuddin Eumi, Roland Goecke, Nadine Marcus,
and Hussein Abbass. 2027. A Deterministic Motion Grammar
for Intent Verification in Multimodal Robot-Swarm
Interfaces. In 32nd International Conference on
Intelligent User Interfaces (IUI '27), February 8–11,
2027, Helsinki, Finland. ACM, New York, NY, USA, 16 pages.

https://doi.org/10.1145/3817122.3872938

### BibTeX

```bibtex
@inproceedings{eumi2027motiongrammar,
  author = {Eumi, Ettilla Mohiuddin and
            Goecke, Roland and
            Marcus, Nadine and
            Abbass, Hussein},
  title = {A Deterministic Motion Grammar for Intent
           Verification in Multimodal Robot-Swarm Interfaces},
  booktitle = {32nd International Conference on
               Intelligent User Interfaces (IUI '27)},
  year = {2027},
  publisher = {Association for Computing Machinery},
  address = {New York, NY, USA},
  location = {Helsinki, Finland},
  numpages = {16},
  doi = {10.1145/3817122.3872938},
  url = {https://doi.org/10.1145/3817122.3872938}
}
```

---

## Research Attribution and Usage

SwarmChat is an ongoing research project at UNSW.

The materials associated with this repository are
intended to support scientific transparency,
academic inspection and reproducibility of the
reported paper-specific evaluation.

The accompanying ACM manuscript carries the
Creative Commons Attribution 4.0 International
licence (CC BY 4.0).

The publication licence is distinct from the
licensing arrangements for repository source
code, datasets and other artifact materials.

No separate public reuse licence is currently
granted for the repository materials. Reuse remains
subject to applicable rights and licensing terms.

Please cite the corresponding publication when
referencing this research.

---

<div align="center">

### SwarmChat

**Intelligent Multimodal Human–Swarm Interaction**

From flexible communication to deterministic intent verification.

**UNSW · ICSI 2025 · ACM IUI 2027**

</div>
