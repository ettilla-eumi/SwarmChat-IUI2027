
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
![Artifact](https://img.shields.io/badge/Artifact-Under%20Preparation-D97706?style=for-the-badge)

[Overview](#research-overview) •
[Architecture](#conceptual-architecture) •
[Evaluation](#experimental-evaluation) •
[Results](#experimental-results) •
[Artifact](#research-artifact) •
[Publications](#research-evolution-and-previous-publication)

</div>

---

## Research Overview

SwarmChat is an ongoing research framework investigating
intelligent multimodal interaction between humans and
robotic swarms.

Flexible multimodal interaction allows humans to communicate
task intentions through language, speech, gestures and
direct interface controls. However, interpreted instructions
may remain incomplete, inconsistent or unresolved before
downstream autonomy acts.

This work introduces a deterministic Motion Grammar as
an explicit intent-verification layer for multimodal
robot-swarm interfaces.

The proposed approach verifies interpreted task specifications
before forwarding them to downstream autonomy, separating
intent verification from planning, reactive action selection
and robot execution.

### Research Objectives

- Explicit representation of execution-relevant task information.
- Deterministic verification of interpreted multimodal intent.
- Identification of incomplete, inconsistent and unresolved instructions.
- Reason-coded verification outcomes.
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

---

## Research Focus

| Component | Research responsibility |
|---|---|
| Multimodal interaction | Communication through multiple supported input channels |
| Canonicalisation | Mapping controlled inputs into canonical intent |
| Motion Grammar | Explicit task representation and deterministic verification |
| Verification decision | Forwarding only when required checks succeed |
| Reason-coded outcomes | Identification of verification failures |
| Downstream autonomy | Planning and execution responsibilities beyond intent verification |

The Motion Grammar complements Behaviour Trees and
downstream autonomy rather than replacing their
reactive execution responsibilities.

---

## Evaluated Tasks

The controlled evaluation considers four bounded
robot-swarm task families.

| Navigate | Patrol | Search | Rescue |
|:---:|:---:|:---:|:---:|
| Destination-oriented movement | Ordered waypoint traversal | Target detection and reporting | Coordinated simulated rescue operations |

### Simulation Environments

| Open Field | City Park | Wall Maze |
|:---:|:---:|:---:|
| Feasible | Moderate | Hard |

The execution evaluation uses ten virtual
differential-drive robots in ROS/Gazebo simulation.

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
| Study 3 — Computational efficiency | Measure representation-specific processing and structural costs |

### Evaluation Scale

| Evaluation component | Recorded scale |
|---|---:|
| Specification coverage | 64 cases |
| Factorial intent benchmark | 400 cases |
| Representation comparison | 1,200 outputs |
| Component ablation | 2,400 outputs |
| Grammar-aware mutation testing | 900 records |
| Multimodal canonicalisation | 240 cases |
| Ten-robot Gazebo execution | 180 trials |
| Computational profiling | 7,200 measurements |

### Supplementary BT+ Evaluation

A supplementary Behaviour Tree condition with explicit
reference guards (BT+) examines whether the observed
verification difference is attributable to reference
checking rather than the representation formalism alone.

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

---

## Experimental Results

### Study 1 — Intent Verification

The original comparison evaluates three representations
using the same canonical task plan.

| Representation | Decision accuracy | Valid acceptance | Invalid rejection |
|---|---:|---:|---:|
| Generic object | 50% | 100% | 0% |
| Behaviour Tree | 75% | 100% | 50% |
| Motion Grammar | 100% | 100% | 100% |

### Supplementary Baseline Comparison

| Representation | Correct decisions | Decision accuracy |
|---|---:|---:|
| Generic object | 200/400 | 50% |
| Behaviour Tree | 300/400 | 75% |
| Motion Grammar | 400/400 | 100% |
| Behaviour Tree with reference guards (BT+) | 400/400 | 100% |

The supplementary comparison demonstrates that
explicit reference checking can also address unresolved
intent within a Behaviour Tree representation.

The observed benefit is therefore attributed to the
implemented verification mechanisms rather than a
capability exclusive to the Motion Grammar formalism.

These findings are bounded to the declared controlled
benchmark and do not establish performance for arbitrary
natural-language instructions or physical deployment.

### Study 2 — Execution Grounding

The execution study examines whether verified valid
task plans remain compatible with a shared ten-robot
simulation executor.

The complete evaluation contains 180 scheduled trials,
with 51 version-consistent blocks used for the primary
paired analysis.

| Representation | Full success in primary analysis |
|---|---:|
| Generic object | 30/51 |
| Behaviour Tree | 32/51 |
| Motion Grammar | 32/51 |

No statistically significant full-trial success
difference was detected across the three representations
(p = .670).

These results support execution compatibility rather
than execution superiority or equivalence between
the structured representations.

### Study 3 — Computational Efficiency

| Representation | Original median processing time |
|---|---:|
| Generic object | 0.980 ms |
| Behaviour Tree | 1.171 ms |
| Motion Grammar | 1.153 ms |

The Motion Grammar adds a paired case-level median
processing cost of 0.172 ms relative to the generic object.

In the separate supplementary profiling evaluation,
BT+ adds a paired case-level median processing cost
of 0.331 ms relative to the original Behaviour Tree
condition.

The original and supplementary profiling measurements
are interpreted separately.

---

## Research Boundaries

The evaluation investigates deterministic intent
verification within a declared four-task vocabulary
and controlled simulation configuration.

The reported evaluation does not establish:

- Verification accuracy for arbitrary human instructions.
- Live speech or gesture recognition performance.
- Human trust, cognitive load or interaction preference.
- Physical-system safety certification.
- Execution superiority over Behaviour Tree.
- Generalisation beyond the declared evaluation conditions.

These questions represent distinct directions for
subsequent research.

---

## Research Artifact

### Artifact Scope

This repository is being prepared as a paper-specific
research artifact supporting the controlled evaluation
reported in the accompanying manuscript.

The planned release includes:

| Material | Purpose |
|---|---|
| Evaluation datasets | Inspection of controlled experimental cases |
| Recorded experimental results | Verification of reported evaluation findings |
| Benchmark case-generation scripts | Reproduction of controlled test cases |
| Analysis and reproduction scripts | Reconstruction of reported evaluation analyses |
| Supplementary BT+ records | Inspection of the stronger-baseline comparison |
| Reproducibility documentation | Explanation of evaluation procedures and artifact scope |

The original experimental records and supplementary
evaluation are maintained separately.

### Reproducibility

The artifact is scoped to the controlled evaluation
reported in this paper.

Reproduction of the recorded Gazebo analysis is
distinguished from independent rerunning of the
historical robot simulations.

Recovered source and reconstructed analysis scripts
will be identified separately from the original
recorded experimental data.

The broader SwarmChat framework and its ongoing
development remain outside the scope of this
paper-specific release.

### Release Status

The research artifact is currently under preparation
and internal review.

The release inventory, reproduction instructions,
licensing information and persistent identifier will
be provided following finalisation.

---

## Current Publication

<div align="center">

![Conference](https://img.shields.io/badge/ACM-IUI%202027-203864?style=for-the-badge)
![Location](https://img.shields.io/badge/Helsinki-Finland-00897B?style=for-the-badge)

</div>

**A Deterministic Motion Grammar for Intent Verification
in Multimodal Robot-Swarm Interfaces**

**Ettilla Mohiuddin Eumi**, Roland Goecke,
Nadine Marcus, and Hussein Abbass.

ACM International Conference on Intelligent User
Interfaces (IUI 2027).

February 8–11, 2027 · Helsinki, Finland.

**Publication status:** Conditionally accepted;
camera-ready preparation.

Publication and artifact links will be added
following finalisation.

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

Springer · Lecture Notes in Computer Science
· Volume 16011 · pp. 181–192.

🏆 **Best Student Paper Award — ICSI 2025**

[![Springer](https://img.shields.io/badge/Springer-Publication-003B71?style=for-the-badge)](https://doi.org/10.1007/978-981-95-0982-9_15)
[![arXiv](https://img.shields.io/badge/arXiv-2509.16920-B31B1B?style=for-the-badge)](https://arxiv.org/abs/2509.16920)

The earlier SwarmChat research introduces an LLM-based,
context-aware multimodal interaction system supporting
flexible communication between humans and robotic swarms.

The present work investigates deterministic
intent verification as a distinct computational
responsibility within the broader research direction.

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

## Research Attribution and Usage

SwarmChat is an ongoing research project at UNSW.

The materials associated with this repository are
intended to support scientific transparency,
academic inspection and reproducibility of the
reported paper-specific evaluation.

Please cite the corresponding publication when
referencing the research.

Copyright, ownership, release permissions and
licensing will be confirmed before public distribution.

---

<div align="center">

### SwarmChat

**Intelligent Multimodal Human–Swarm Interaction**

From flexible communication to deterministic intent verification.

**UNSW · ICSI 2025 · ACM IUI 2027**

</div>
