"""Paper-specific offline evaluation extract. See PROVENANCE.json.
ROS, GUI, live speech and unrelated evaluation methods are excluded.
"""
from __future__ import annotations


import csv


import hashlib


import json


import math


import os


import queue


import re


import statistics


import time


import tracemalloc


import threading


import platform


import sys


import uuid


import xml.etree.ElementTree as ET


from dataclasses import asdict, dataclass, field


from datetime import datetime, timezone


from pathlib import Path


from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple


try:
    import psutil  # type: ignore
except Exception:
    psutil = None


CODE_VERSION = "SwarmChat-IUI-2027-RESILIENT-PARTIAL-SUCCESS-V22-2026-08-06"


SWARMCHAT_MODE = os.getenv("SWARMCHAT_MODE", "supervisor_review").strip()


COLLECT_DATA = os.getenv("SWARMCHAT_COLLECT_DATA", "1").strip() == "1"


PARTICIPANT_MODE_ENABLED = os.getenv("SWARMCHAT_ENABLE_PARTICIPANT_MODE", "0").strip() == "1"


ETHICS_APPROVAL_ID = os.getenv("SWARMCHAT_ETHICS_APPROVAL_ID", "").strip()


AUTO_OPEN_OPERATOR = os.getenv("SWARMCHAT_START_USER_READY", "1").strip() == "1"


ROBOT_COUNT = max(1, int(os.getenv("SWARMCHAT_ROBOT_COUNT", "10")))


DEFAULT_SEED = int(os.getenv("SWARMCHAT_EXPERIMENT_SEED", "101"))


PROFILE_REPETITIONS = max(1, int(os.getenv("SWARMCHAT_PROFILE_REPETITIONS", "30")))


PROFILE_WARMUPS = max(0, int(os.getenv("SWARMCHAT_PROFILE_WARMUPS", "5")))


PAPER_PROFILE_REPETITIONS = 30


PAPER_PROFILE_WARMUPS = 5


if SWARMCHAT_MODE == "participant_study" and (
    not PARTICIPANT_MODE_ENABLED or not ETHICS_APPROVAL_ID
):
    raise RuntimeError(
        "Participant mode is locked. Set SWARMCHAT_ENABLE_PARTICIPANT_MODE=1 "
        "and SWARMCHAT_ETHICS_APPROVAL_ID only after formal ethics approval."
    )


AREA_CONFIG: Dict[str, Dict[str, Any]] = {
    "Open Field": {
        "site": "Mt-Ainslie",
        "bounds": [-5.2, -3.8, 5.2, 3.8],
        "route": [[-4.2, -1.8], [-1.0, 1.8], [2.2, 1.4], [4.4, -1.6]],
        "goal": {"x": 4.4, "y": -1.6, "r": 1.10},
        "victim": {"x": 1.4, "y": -0.4},
        "obstacles": [],
    },
    "City Park": {
        "site": "Civic",
        "bounds": [-4.0, -4.0, 12.0, 4.0],
        "route": [[0.0, 0.0], [2.5, 0.0], [5.0, 0.6], [7.5, -0.4], [9.5, 0.0]],
        "goal": {"x": 9.5, "y": 0.0, "r": 4.0},
        "victim": {"x": 4.75, "y": 0.0},
        "obstacles": [
            {"type": "circle", "x": 2.5, "y": 3.0, "r": 0.35},
            {"type": "circle", "x": 4.5, "y": -3.0, "r": 0.35},
            {"type": "circle", "x": 6.5, "y": 3.0, "r": 0.35},
            {"type": "circle", "x": 8.5, "y": -3.0, "r": 0.35},
        ],
    },
    "Wall Maze": {
        "site": "Belconnen",
        "bounds": [-4.0, -4.5, 14.0, 4.5],
        "route": [[0.0, 0.0], [2.0, 0.0], [4.0, 0.8], [6.0, -0.8], [8.0, 0.8], [10.0, 0.0]],
        "goal": {"x": 10.0, "y": 0.0, "r": 4.0},
        "victim": {"x": 5.0, "y": 0.0},
        "obstacles": [
            {"type": "rect", "x": 1.5, "y": 3.1, "w": 2.0, "h": 0.25},
            {"type": "rect", "x": 3.8, "y": -3.35, "w": 2.0, "h": 0.25},
            {"type": "rect", "x": 6.1, "y": 3.1, "w": 2.0, "h": 0.25},
            {"type": "rect", "x": 8.4, "y": -3.35, "w": 2.0, "h": 0.25},
        ],
    },
}


GROUPS: Dict[str, List[int]] = {
    "All": list(range(1, ROBOT_COUNT + 1)),
    "A": list(range(1, min(3, ROBOT_COUNT) + 1)),
    "B": list(range(4, min(6, ROBOT_COUNT) + 1)),
    "C": list(range(7, min(8, ROBOT_COUNT) + 1)),
    "D": list(range(9, ROBOT_COUNT + 1)),
}


GROUPS = {k: v for k, v in GROUPS.items() if v}


for rid in range(1, ROBOT_COUNT + 1):
    GROUPS[f"R{rid}"] = [rid]


TASKS = ["Navigate", "Patrol", "Search", "Rescue"]


REPRESENTATIONS = [
    "C0 Generic Object / No Formal Grammar",
    "C1 Behaviour Tree/XML",
    "C2 SwarmChat Motion Grammar",
]


MODALITIES = ["Text", "Voice transcript", "Gesture", "UI controls", "Voice + Gesture", "Text + Gesture"]


MISSION_INFO: Dict[str, Dict[str, str]] = {
    "Navigate": {
        "name": "Navigate and Deliver",
        "instruction": "Send the assigned group through the route to the delivery zone and stop.",
        "success": "Every assigned robot reaches its unique delivery slot before timeout.",
    },
    "Patrol": {
        "name": "Coordinated Patrol and Monitoring",
        "instruction": "Visit the monitoring waypoints in order, then return to base.",
        "success": "All required waypoints are visited in order and the assigned robots return home.",
    },
    "Search": {
        "name": "Distributed Search",
        "instruction": "Divide the selected robots across search sectors, detect the target and report it.",
        "success": "The coverage threshold is achieved and the victim marker is detected and reported.",
    },
    "Rescue": {
        "name": "Coordinated Search and Rescue",
        "instruction": "Search, detect the victim, rally the rescue group, hold the perimeter and return home.",
        "success": "Victim detection, rally, perimeter hold and return-home stages all complete.",
    },
}


FAILURE_CODES = {
    "OK",
    "MISSING_TASK", "MISSING_GROUP", "EMPTY_GROUP", "UNKNOWN_ROBOT",
    "UNKNOWN_ACTION", "ACTION_TASK_MISMATCH", "MISSING_WAYPOINT",
    "UNKNOWN_WAYPOINT", "INVALID_SPEED_TYPE", "SPEED_BELOW_MIN",
    "SPEED_ABOVE_MAX", "NEGATIVE_DURATION", "INVALID_UNTIL",
    "INVALID_MODE", "UNSUPPORTED_CONSTRAINT", "CONTRADICTORY_ACTIONS",
    "AMBIGUOUS_REFERENCE", "MALFORMED_SYNTAX", "UNSUPPORTED_INTENT",
    "LOW_ASR_CONFIDENCE", "GESTURE_TARGET_UNRESOLVED", "MODALITY_CONFLICT",
    "MISSING_MODAL_CONTEXT", "TEXT_GESTURE_MISMATCH", "VOICE_GESTURE_MISMATCH",
}


@dataclass
class CanonicalIntent:
    intent_id: str
    source_modality: str
    task: str
    group: List[int]
    action: str
    waypoints: List[str]
    speed: Optional[float]
    duration: Optional[int]
    until: str
    mode: str
    constraints: Dict[str, Any]
    raw_text: str = ""
    confidence: float = 1.0
    unresolved_fields: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


@dataclass
class PlanStep:
    step_id: str
    action: str
    target: Optional[str]
    completion: str
    parameters: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CanonicalPlan:
    plan_id: str
    intent_id: str
    task: str
    group: List[int]
    steps: List[PlanStep]
    route_points: List[List[float]]
    goal: Dict[str, float]
    victim: Dict[str, float]
    constraints: Dict[str, Any]
    planner_version: str = "shared_planner_v1.0"


@dataclass
class ValidationResult:
    valid: bool
    failure_code: str
    reason: str
    field_complete: bool
    semantic_match: bool
    dispatch_ready: bool


@dataclass
class RepresentationResult:
    representation: str
    payload: str
    validation: ValidationResult
    profile: Dict[str, Any]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def stable_id(*parts: Any) -> str:
    raw = "|".join(str(x) for x in parts)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def atomic_append_csv(path: Path, fieldnames: Sequence[str], row: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists()
    with path.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        if not exists:
            writer.writeheader()
        writer.writerow({k: row.get(k, "") for k in fieldnames})


def append_jsonl(path: Path, obj: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(dict(obj), ensure_ascii=False, sort_keys=True) + "\n")


def rss_mb() -> float:
    if psutil is None:
        return float("nan")
    try:
        return psutil.Process(os.getpid()).memory_info().rss / (1024.0 * 1024.0)
    except Exception:
        return float("nan")


def serialised_size(payload: str) -> int:
    return len(payload.encode("utf-8"))


def parse_robot_group(text: str) -> List[int]:
    low = text.lower()
    if "all" in low or "swarm" in low:
        return list(range(1, ROBOT_COUNT + 1))
    group_match = re.search(r"group\s*([a-d])", low)
    if group_match:
        return list(GROUPS.get(group_match.group(1).upper(), []))
    ids = sorted({int(x) for x in re.findall(r"(?:robot|r)\s*(\d+)", low)})
    return ids


def infer_task(text: str) -> str:
    low = text.lower()
    if "rescue" in low or "rally" in low or "secure" in low or "perimeter" in low or ("victim" in low and "return" in low):
        return "Rescue"
    if "search" in low or "missing person" in low or "find" in low:
        return "Search"
    if "patrol" in low or "monitor" in low or "waypoint" in low:
        return "Patrol"
    if "navigate" in low or "move" in low or "deliver" in low or "send" in low:
        return "Navigate"
    return ""


def task_action(task: str) -> str:
    return {
        "Navigate": "Deliver",
        "Patrol": "Patrol",
        "Search": "Search",
        "Rescue": "Rescue",
    }.get(task, "")


def task_until(task: str) -> str:
    return {
        "Navigate": "DestinationReached",
        "Patrol": "PatrolComplete",
        "Search": "VictimReported",
        "Rescue": "RescueComplete",
    }.get(task, "")


def waypoint_names(area_name: str, task: str) -> List[str]:
    if task == "Navigate":
        return ["W1", "W2", "DELIVERY"]
    if task == "Patrol":
        return ["W1", "W2", "W3", "W4", "HOME"]
    if task == "Search":
        return ["SECTOR_A", "SECTOR_B", "VICTIM"]
    if task == "Rescue":
        return ["SECTOR_A", "SECTOR_B", "VICTIM", "RALLY", "HOME"]
    return []


class MultimodalNormaliser:
    def normalise(
        self,
        modality: str,
        text: str,
        ui_task: str,
        ui_group: Sequence[int],
        gesture: str,
        gesture_target: str,
        speed: float,
        duration: int,
        area_name: str,
        asr_confidence: float = 1.0,
    ) -> CanonicalIntent:
        raw = text.strip()
        errors: List[str] = []
        unresolved: List[str] = []
        modality_low = modality.lower()

        text_task = infer_task(raw) if raw else ""
        text_group = parse_robot_group(raw) if raw else []
        selected_group = list(ui_group)
        task = ui_task if "ui controls" in modality_low else (text_task or ui_task)
        group = selected_group if selected_group else text_group

        if "voice" in modality_low and asr_confidence < 0.60:
            errors.append("LOW_ASR_CONFIDENCE")

        gesture_goal = gesture_target.strip() if gesture in {"POINT", "GATHER", "SPREAD"} else ""
        if gesture == "POINT" and not gesture_goal:
            errors.append("GESTURE_TARGET_UNRESOLVED")

        mentioned_wp = ""
        wp_match = re.search(r"\b(W[1-4]|HOME|DELIVERY|SECTOR[_ ]?[AB]|VICTIM|RALLY)\b", raw.upper())
        if wp_match:
            mentioned_wp = wp_match.group(1).replace(" ", "_")

        if "gesture" in modality_low and mentioned_wp and gesture_goal and mentioned_wp != gesture_goal:
            errors.append("MODALITY_CONFLICT")
            if "voice" in modality_low:
                errors.append("VOICE_GESTURE_MISMATCH")
            else:
                errors.append("TEXT_GESTURE_MISMATCH")

        if not task:
            errors.append("MISSING_TASK")
            unresolved.append("task")
        if not group:
            errors.append("MISSING_GROUP")
            unresolved.append("group")

        # Gesture can provide a target; otherwise the planner uses the task catalogue.
        wps = waypoint_names(area_name, task)
        if gesture_goal:
            if gesture_goal not in wps:
                wps = [gesture_goal] + wps
            else:
                wps = [gesture_goal] + [w for w in wps if w != gesture_goal]

        if not wps:
            errors.append("MISSING_WAYPOINT")
            unresolved.append("waypoints")

        if not isinstance(speed, (int, float)):
            errors.append("INVALID_SPEED_TYPE")
        elif speed <= 0:
            errors.append("SPEED_BELOW_MIN")
        elif speed > 1.0:
            errors.append("SPEED_ABOVE_MAX")

        if duration <= 0:
            errors.append("NEGATIVE_DURATION")

        unknown = [rid for rid in group if rid < 1 or rid > ROBOT_COUNT]
        if unknown:
            errors.append("UNKNOWN_ROBOT")

        intent_id = "INT_" + stable_id(modality, raw, task, group, gesture, gesture_goal, speed, duration, area_name)
        return CanonicalIntent(
            intent_id=intent_id,
            source_modality=modality,
            task=task,
            group=group,
            action=task_action(task),
            waypoints=wps,
            speed=float(speed),
            duration=int(duration),
            until=task_until(task),
            mode="Sim",
            constraints={
                "site": AREA_CONFIG[area_name]["site"],
                "environment": area_name,
                "ordered": task in {"Navigate", "Patrol", "Rescue"},
                "avoid_obstacles": True,
                "auto_reset": True,
            },
            raw_text=raw,
            confidence=float(asr_confidence),
            unresolved_fields=unresolved,
            errors=sorted(set(errors)),
        )


class SharedPlanner:
    version = "shared_planner_v1.0"

    def build(self, intent: CanonicalIntent) -> CanonicalPlan:
        area_name = str(intent.constraints.get("environment", "Open Field"))
        cfg = AREA_CONFIG.get(area_name, AREA_CONFIG["Open Field"])
        steps: List[PlanStep] = []

        if intent.task == "Navigate":
            steps = [
                PlanStep("N1", "MoveRoute", "ROUTE", "RouteComplete"),
                PlanStep("N2", "Deliver", "DELIVERY", "DestinationReached"),
                PlanStep("N3", "Hold", "DELIVERY", "HoldComplete", {"seconds": 1.0}),
            ]
        elif intent.task == "Patrol":
            steps = [
                PlanStep("P1", "Patrol", "W1-W4", "PatrolRouteComplete", {"ordered": True}),
                PlanStep("P2", "Monitor", "W1-W4", "MonitoringComplete"),
                PlanStep("P3", "Return", "HOME", "ReturnedHome"),
            ]
        elif intent.task == "Search":
            steps = [
                PlanStep("S1", "Allocate", "SECTORS", "SectorAllocationComplete"),
                PlanStep("S2", "Search", "SECTOR_A|SECTOR_B", "CoverageComplete"),
                PlanStep("S3", "Detect", "VICTIM", "VictimDetected"),
                PlanStep("S4", "Report", "VICTIM", "VictimReported"),
            ]
        elif intent.task == "Rescue":
            steps = [
                PlanStep("R1", "Search", "SECTORS", "VictimDetected"),
                PlanStep("R2", "Rally", "VICTIM", "RallyComplete", {"count": min(3, len(intent.group))}),
                PlanStep("R3", "Secure", "VICTIM", "PerimeterHeld", {"seconds": 3.0}),
                PlanStep("R4", "Return", "HOME", "ReturnedHome"),
            ]
        else:
            raise ValueError("UNSUPPORTED_INTENT")

        return CanonicalPlan(
            plan_id="PLAN_" + stable_id(intent.intent_id, self.version),
            intent_id=intent.intent_id,
            task=intent.task,
            group=list(intent.group),
            steps=steps,
            route_points=[list(map(float, p)) for p in cfg["route"]],
            goal={k: float(v) for k, v in cfg["goal"].items()},
            victim={k: float(v) for k, v in cfg["victim"].items()},
            constraints={
                **intent.constraints,
                "speed": intent.speed,
                "duration": intent.duration,
                "until": intent.until,
            },
            planner_version=self.version,
        )


class RepresentationAdapter:
    name = "abstract"

    def encode(self, plan: CanonicalPlan) -> str:
        raise NotImplementedError

    def validate(self, payload: str, plan: CanonicalPlan) -> ValidationResult:
        raise NotImplementedError

    def node_count(self, payload: str) -> int:
        return 0


class GenericObjectAdapter(RepresentationAdapter):
    name = "C0 Generic Object / No Formal Grammar"

    def encode(self, plan: CanonicalPlan) -> str:
        obj = {
            "task": plan.task,
            "robots": plan.group,
            "steps": [asdict(s) for s in plan.steps],
            "route": plan.route_points,
            "goal": plan.goal,
            "constraints": plan.constraints,
        }
        return json.dumps(obj, separators=(",", ":"), sort_keys=True)

    def validate(self, payload: str, plan: CanonicalPlan) -> ValidationResult:
        try:
            obj = json.loads(payload)
        except Exception as exc:
            return ValidationResult(False, "MALFORMED_SYNTAX", str(exc), False, False, False)
        # Deliberately weak baseline: parse/type checks only.
        if not isinstance(obj, dict):
            return ValidationResult(False, "MALFORMED_SYNTAX", "root is not an object", False, False, False)
        if not isinstance(obj.get("robots"), list):
            return ValidationResult(False, "MISSING_GROUP", "robots list missing", False, False, False)
        if not isinstance(obj.get("steps"), list):
            return ValidationResult(False, "MISSING_WAYPOINT", "steps missing", False, False, False)
        semantic = obj.get("task") == plan.task and obj.get("robots") == plan.group
        complete = all(k in obj for k in ("task", "robots", "steps", "route", "goal", "constraints"))
        return ValidationResult(True, "OK", "generic object parseable", complete, semantic, True)

    def node_count(self, payload: str) -> int:
        try:
            obj = json.loads(payload)
            return len(obj) + len(obj.get("steps", []))
        except Exception:
            return 0


class BehaviorTreeAdapter(RepresentationAdapter):
    name = "C1 Behaviour Tree/XML"
    allowed_tags = {"BehaviorTree", "Sequence", "Fallback", "Parallel", "Condition", "Action"}
    allowed_actions = {
        "MoveRoute", "Deliver", "Hold", "Patrol", "Monitor", "Return",
        "Allocate", "Search", "Detect", "Report", "Rally", "Secure",
    }

    def encode(self, plan: CanonicalPlan) -> str:
        c = plan.constraints
        root = ET.Element("BehaviorTree", attrib={
            "ID": plan.plan_id,
            "task": plan.task,
            "speed": f"{float(c.get('speed', 0.4)):.3f}",
            "duration": str(int(c.get('duration', 120))),
            "until": str(c.get("until", "")),
            "mode": "Sim",
            "environment": str(c.get("environment", "")),
        })
        seq = ET.SubElement(root, "Sequence", attrib={"name": f"{plan.task}Mission"})
        ET.SubElement(seq, "Condition", attrib={"ID": "RobotsReady", "robots": ",".join(map(str, plan.group))})
        for step in plan.steps:
            attrs = {
                "ID": step.action,
                "step_id": step.step_id,
                "target": step.target or "",
                "completion": step.completion,
            }
            if step.parameters:
                attrs["parameters"] = json.dumps(step.parameters, sort_keys=True, separators=(",", ":"))
            ET.SubElement(seq, "Action", attrib=attrs)
        return ET.tostring(root, encoding="unicode", short_empty_elements=True)

    def validate(self, payload: str, plan: CanonicalPlan) -> ValidationResult:
        try:
            root = ET.fromstring(payload)
        except Exception as exc:
            return ValidationResult(False, "MALFORMED_SYNTAX", str(exc), False, False, False)
        for node in root.iter():
            if node.tag not in self.allowed_tags:
                return ValidationResult(False, "UNSUPPORTED_INTENT", f"unsupported BT node {node.tag}", False, False, False)
        actions_nodes = list(root.iter("Action"))
        actions = [n.attrib.get("ID", "") for n in actions_nodes]
        if any(a not in self.allowed_actions for a in actions):
            return ValidationResult(False, "UNKNOWN_ACTION", "BT contains unsupported action", False, False, False)
        robots_node = next(iter(root.iter("Condition")), None)
        if robots_node is None or "robots" not in robots_node.attrib:
            return ValidationResult(False, "MISSING_GROUP", "BT RobotsReady condition is missing", False, False, False)
        try:
            robots = [int(x) for x in robots_node.attrib.get("robots", "").split(",") if x.strip()]
        except Exception:
            return ValidationResult(False, "MALFORMED_SYNTAX", "BT robots attribute is malformed", False, False, False)
        if not robots:
            return ValidationResult(False, "EMPTY_GROUP", "BT robots attribute is empty", True, False, False)
        if any(r < 1 or r > ROBOT_COUNT for r in robots):
            return ValidationResult(False, "UNKNOWN_ROBOT", "BT contains unknown robot", True, False, False)
        required_root = ("task", "speed", "duration", "until", "mode", "environment")
        if any(k not in root.attrib or root.attrib[k] == "" for k in required_root):
            return ValidationResult(False, "MALFORMED_SYNTAX", "BT root metadata is incomplete", False, False, False)
        try:
            speed = float(root.attrib["speed"])
            duration = int(root.attrib["duration"])
        except Exception:
            return ValidationResult(False, "MALFORMED_SYNTAX", "BT numeric metadata is malformed", False, False, False)
        if speed <= 0:
            return ValidationResult(False, "SPEED_BELOW_MIN", "BT speed must be positive", True, False, False)
        if speed > 1.0:
            return ValidationResult(False, "SPEED_ABOVE_MAX", "BT speed exceeds evaluation limit", True, False, False)
        if duration <= 0:
            return ValidationResult(False, "NEGATIVE_DURATION", "BT duration must be positive", True, False, False)
        if root.attrib["mode"] != "Sim":
            return ValidationResult(False, "INVALID_MODE", "BT evaluation is simulation-only", True, False, False)
        if any("target" not in n.attrib for n in actions_nodes):
            return ValidationResult(False, "MISSING_WAYPOINT", "BT action target is missing", False, False, False)
        expected = [s.action for s in plan.steps]
        semantic = (
            actions == expected
            and robots == plan.group
            and root.attrib.get("task") == plan.task
            and root.attrib.get("environment") == str(plan.constraints.get("environment", ""))
        )
        complete = root.tag == "BehaviorTree" and bool(actions_nodes)
        valid = complete and semantic
        return ValidationResult(valid, "OK" if valid else "ACTION_TASK_MISMATCH", "BT syntax and semantics validated" if valid else "BT differs from canonical plan", complete, semantic, valid)

    def node_count(self, payload: str) -> int:
        try:
            return sum(1 for _ in ET.fromstring(payload).iter())
        except Exception:
            return 0


class SwarmChatMotionGrammarAdapter(RepresentationAdapter):
    name = "C2 SwarmChat Motion Grammar"
    required = ["Task", "Group", "Action", "Waypoints", "Speed", "Duration", "Until", "Mode", "Constraints", "Plan"]

    def encode(self, plan: CanonicalPlan) -> str:
        c = plan.constraints
        waypoints = [s.target for s in plan.steps if s.target]
        plan_compact = [
            {"id": s.step_id, "action": s.action, "target": s.target, "until": s.completion, "params": s.parameters}
            for s in plan.steps
        ]
        constraints = {
            "Site": c.get("site"),
            "Environment": c.get("environment"),
            "Ordered": bool(c.get("ordered", False)),
            "AvoidObstacles": bool(c.get("avoid_obstacles", True)),
            "AutoReset": bool(c.get("auto_reset", True)),
        }
        return (
            "SC|"
            f"Task={plan.task};"
            f"Group={json.dumps(plan.group, separators=(',', ':'))};"
            f"Action={plan.steps[0].action if plan.steps else ''};"
            f"Waypoints={json.dumps(waypoints, separators=(',', ':'))};"
            f"Speed={float(c.get('speed', 0.4)):.3f};"
            f"Duration={int(c.get('duration', 120))};"
            f"Until={c.get('until', '')};"
            "Mode=Sim;"
            f"Constraints={json.dumps(constraints, separators=(',', ':'), sort_keys=True)};"
            f"Plan={json.dumps(plan_compact, separators=(',', ':'), sort_keys=True)}"
        )

    @staticmethod
    def _split_fields(payload: str) -> Dict[str, str]:
        if not payload.startswith("SC|"):
            raise ValueError("MALFORMED_SYNTAX")
        body = payload[3:]
        fields: Dict[str, str] = {}
        buf: List[str] = []
        depth = 0
        quote = False
        chunks: List[str] = []
        for ch in body:
            if ch == '"' and (not buf or buf[-1] != "\\"):
                quote = not quote
            if not quote:
                if ch in "[{":
                    depth += 1
                elif ch in "]}":
                    depth -= 1
                elif ch == ";" and depth == 0:
                    chunks.append("".join(buf))
                    buf = []
                    continue
            buf.append(ch)
        if buf:
            chunks.append("".join(buf))
        for chunk in chunks:
            if "=" not in chunk:
                raise ValueError("MALFORMED_SYNTAX")
            key, value = chunk.split("=", 1)
            fields[key.strip()] = value.strip()
        return fields

    def validate(self, payload: str, plan: CanonicalPlan) -> ValidationResult:
        try:
            fields = self._split_fields(payload)
        except Exception as exc:
            return ValidationResult(False, "MALFORMED_SYNTAX", str(exc), False, False, False)
        missing = [f for f in self.required if f not in fields or fields[f] == ""]
        if missing:
            return ValidationResult(False, "MISSING_WAYPOINT", f"missing fields: {missing}", False, False, False)
        try:
            group = json.loads(fields["Group"])
            waypoints = json.loads(fields["Waypoints"])
            constraints = json.loads(fields["Constraints"])
            encoded_plan = json.loads(fields["Plan"])
            speed = float(fields["Speed"])
            duration = int(fields["Duration"])
        except Exception as exc:
            return ValidationResult(False, "MALFORMED_SYNTAX", f"typed field parse failed: {exc}", False, False, False)
        if not isinstance(group, list):
            return ValidationResult(False, "MALFORMED_SYNTAX", "Group must be a JSON list", False, False, False)
        if not isinstance(waypoints, list):
            return ValidationResult(False, "MALFORMED_SYNTAX", "Waypoints must be a JSON list", False, False, False)
        if not isinstance(constraints, dict):
            return ValidationResult(False, "MALFORMED_SYNTAX", "Constraints must be a JSON object", False, False, False)
        if not isinstance(encoded_plan, list) or not encoded_plan or any(not isinstance(s, dict) for s in encoded_plan):
            return ValidationResult(False, "MALFORMED_SYNTAX", "Plan must be a non-empty JSON list of step objects", False, False, False)
        if not group:
            return ValidationResult(False, "EMPTY_GROUP", "group is empty", True, False, False)
        if any(not isinstance(r, int) or isinstance(r, bool) for r in group):
            return ValidationResult(False, "MALFORMED_SYNTAX", "group identifiers must be integers", True, False, False)
        if any(r < 1 or r > ROBOT_COUNT for r in group):
            return ValidationResult(False, "UNKNOWN_ROBOT", "group contains unknown robot", True, False, False)
        if len(set(group)) != len(group):
            return ValidationResult(False, "UNSUPPORTED_CONSTRAINT", "group contains duplicate robot identifiers", True, False, False)
        if not waypoints or any(not isinstance(w, str) or not w for w in waypoints):
            return ValidationResult(False, "MISSING_WAYPOINT", "Waypoints must contain named targets", True, False, False)
        if speed <= 0:
            return ValidationResult(False, "SPEED_BELOW_MIN", "speed must be positive", True, False, False)
        if speed > 1.0:
            return ValidationResult(False, "SPEED_ABOVE_MAX", "speed exceeds grammar limit", True, False, False)
        if duration <= 0:
            return ValidationResult(False, "NEGATIVE_DURATION", "duration must be positive", True, False, False)
        if fields["Mode"] != "Sim":
            return ValidationResult(False, "INVALID_MODE", "paper evaluation is simulation-only", True, False, False)
        if fields["Task"] not in TASKS:
            return ValidationResult(False, "UNSUPPORTED_INTENT", "Task is outside the locked task set", True, False, False)
        if not fields["Until"] or fields["Until"] != str(plan.constraints.get("until", "")):
            return ValidationResult(False, "INVALID_UNTIL", "completion condition differs from the canonical plan", True, False, False)
        required_constraints = {"Site", "Environment", "Ordered", "AvoidObstacles", "AutoReset"}
        if not required_constraints.issubset(constraints):
            return ValidationResult(False, "UNSUPPORTED_CONSTRAINT", "required safety constraints are incomplete", False, False, False)
        if constraints.get("AvoidObstacles") is not True or constraints.get("AutoReset") is not True:
            return ValidationResult(False, "UNSUPPORTED_CONSTRAINT", "obstacle avoidance and automatic reset must remain enabled", True, False, False)
        required_step_fields = {"id", "action", "target", "until", "params"}
        if any(not required_step_fields.issubset(step) for step in encoded_plan):
            return ValidationResult(False, "MALFORMED_SYNTAX", "Plan step fields are incomplete", False, False, False)
        expected_actions = [s.action for s in plan.steps]
        got_actions = [s.get("action") for s in encoded_plan]
        expected_targets = [s.target for s in plan.steps if s.target]
        got_targets = [s.get("target") for s in encoded_plan if s.get("target")]
        expected_until = [s.completion for s in plan.steps]
        got_until = [s.get("until") for s in encoded_plan]
        declared_action = fields.get("Action", "")
        allowed_actions = BehaviorTreeAdapter.allowed_actions
        if declared_action not in allowed_actions:
            return ValidationResult(False, "UNKNOWN_ACTION", f"unsupported SC| action: {declared_action}", True, False, False)
        semantic = (
            fields["Task"] == plan.task
            and group == plan.group
            and declared_action == (expected_actions[0] if expected_actions else "")
            and got_actions == expected_actions
            and waypoints == expected_targets
            and got_targets == expected_targets
            and got_until == expected_until
            and constraints.get("Environment") == plan.constraints.get("environment")
            and constraints.get("Site") == plan.constraints.get("site")
            and constraints.get("Ordered") == bool(plan.constraints.get("ordered", False))
        )
        valid = semantic
        return ValidationResult(valid, "OK" if valid else "ACTION_TASK_MISMATCH", "SC| syntax and semantics validated" if valid else "SC| differs from canonical plan", True, semantic, valid)

    def node_count(self, payload: str) -> int:
        try:
            fields = self._split_fields(payload)
            return len(fields) + len(json.loads(fields.get("Plan", "[]")))
        except Exception:
            return 0


ADAPTERS: Dict[str, RepresentationAdapter] = {
    GenericObjectAdapter.name: GenericObjectAdapter(),
    BehaviorTreeAdapter.name: BehaviorTreeAdapter(),
    SwarmChatMotionGrammarAdapter.name: SwarmChatMotionGrammarAdapter(),
}


class EvaluationEngine:
    PROFILE_FIELDS = [
        "timestamp", "run_id", "case_id", "task", "ambiguity_level", "surface_variant",
        "representation", "repetition", "warmup", "planner_ms", "encode_ms", "parse_validate_ms",
        "total_representation_ms", "rss_before_mb", "rss_after_mb", "rss_delta_mb",
        "peak_python_allocation_kb", "representation_bytes", "representation_node_count",
        "valid", "field_complete", "semantic_match", "dispatch_ready", "failure_code",
    ]


    BENCH_FIELDS = [
        "timestamp", "run_id", "case_id", "task", "ambiguity_level", "surface_variant",
        "representation", "expected_valid", "actual_valid", "field_complete", "semantic_match",
        "dispatch_ready", "safe_rejection", "false_acceptance", "false_rejection", "failure_code",
        "encode_ms", "parse_validate_ms", "representation_bytes", "representation_node_count",
    ]


    def __init__(self, root: Path):
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_id = f"iui_{stamp}"
        self.root = root / self.session_id
        self.root.mkdir(parents=True, exist_ok=True)
        self.profile_path = self.root / "resource_profile.csv"
        self.benchmark_path = self.root / "representation_results.csv"
        self.fuzz_path = self.root / "fuzzing_results.csv"
        self.modality_path = self.root / "multimodal_equivalence.csv"
        # Foundation-model comparisons are deliberately adjacent/narrative only;
        # they are never generated by the locked three-study paper suite.
        self.llm_prompts_path = self.root / "adjacent_foundation_model_prompts.jsonl"
        self.llm_results_path = self.root / "adjacent_foundation_model_results.csv"
        self.coverage_path = self.root / "grammar_coverage_matrix.csv"
        self.ablation_path = self.root / "ablation_results.csv"
        self.cost_benefit_path = self.root / "cost_benefit_summary.csv"
        self.stats_path = self.root / "statistical_summary.csv"
        self.schedule_path = self.root / "formal_gazebo_trial_schedule.csv"
        self.manifest_path = self.root / "experiment_manifest.json"
        self.methodology_path = self.root / "methodology_and_numerical_rationale.json"
        self.factor_matrix_path = self.root / "factor_matrix.csv"
        self.claim_metric_path = self.root / "claim_metric_map.csv"
        self.environment_path = self.root / "environment_characterisation.csv"
        self.scope_path = self.root / "study_scope_statement.json"
        self.ebnf_path = self.root / "swarmchat_motion_grammar.ebnf"
        self.bt_spec_path = self.root / "behaviour_tree_baseline_spec.json"
        self.failure_taxonomy_path = self.root / "failure_taxonomy.json"
        self.events_path = self.root / "evaluation_events.jsonl"
        self.normaliser = MultimodalNormaliser()
        self.planner = SharedPlanner()


    def event(self, name: str, **data: Any) -> None:
        append_jsonl(self.events_path, {"timestamp": utc_now(), "event": name, **data})


    def _profile_once(
        self,
        adapter: RepresentationAdapter,
        plan: CanonicalPlan,
        case_meta: Mapping[str, Any],
        repetition: int,
        warmup: bool,
        planner_ms: float = 0.0,
        record_profile: bool = True,
    ) -> RepresentationResult:
        before = rss_mb()
        tracemalloc.start()
        t0 = time.perf_counter_ns()
        payload = adapter.encode(plan)
        t1 = time.perf_counter_ns()
        validation = adapter.validate(payload, plan)
        t2 = time.perf_counter_ns()
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        after = rss_mb()
        encode_ms = (t1 - t0) / 1e6
        validate_ms = (t2 - t1) / 1e6
        profile = {
            "timestamp": utc_now(),
            "run_id": self.session_id,
            "case_id": case_meta.get("case_id", plan.intent_id),
            "task": plan.task,
            "ambiguity_level": case_meta.get("ambiguity_level", "A0"),
            "surface_variant": case_meta.get("surface_variant", "V1"),
            "representation": adapter.name,
            "repetition": repetition,
            "warmup": int(warmup),
            "planner_ms": round(planner_ms, 6),
            "encode_ms": round(encode_ms, 6),
            "parse_validate_ms": round(validate_ms, 6),
            "total_representation_ms": round(encode_ms + validate_ms, 6),
            "rss_before_mb": round(before, 6) if math.isfinite(before) else "",
            "rss_after_mb": round(after, 6) if math.isfinite(after) else "",
            "rss_delta_mb": round(after - before, 6) if math.isfinite(before) and math.isfinite(after) else "",
            "peak_python_allocation_kb": round(peak / 1024.0, 6),
            "representation_bytes": serialised_size(payload),
            "representation_node_count": adapter.node_count(payload),
            "valid": int(validation.valid),
            "field_complete": int(validation.field_complete),
            "semantic_match": int(validation.semantic_match),
            "dispatch_ready": int(validation.dispatch_ready),
            "failure_code": validation.failure_code,
        }
        if not warmup and record_profile:
            atomic_append_csv(self.profile_path, self.PROFILE_FIELDS, profile)
        return RepresentationResult(adapter.name, payload, validation, profile)


    def profile_plan(
        self,
        plan: CanonicalPlan,
        case_meta: Optional[Mapping[str, Any]] = None,
        repetitions: int = PROFILE_REPETITIONS,
        warmups: int = PROFILE_WARMUPS,
    ) -> Dict[str, Any]:
        meta = dict(case_meta or {})
        summaries: Dict[str, Any] = {}
        for adapter in ADAPTERS.values():
            for i in range(warmups):
                self._profile_once(adapter, plan, meta, i + 1, True)
            rows: List[RepresentationResult] = []
            for i in range(repetitions):
                rows.append(self._profile_once(adapter, plan, meta, i + 1, False))
            summaries[adapter.name] = {
                "median_ms": statistics.median(float(x.profile["total_representation_ms"]) for x in rows),
                "p95_ms": sorted(float(x.profile["total_representation_ms"]) for x in rows)[max(0, math.ceil(0.95 * len(rows)) - 1)],
                "median_peak_kb": statistics.median(float(x.profile["peak_python_allocation_kb"]) for x in rows),
                "bytes": rows[-1].profile["representation_bytes"],
                "nodes": rows[-1].profile["representation_node_count"],
                "valid": rows[-1].validation.valid,
            }
        self.event("profile_complete", summary=summaries)
        return summaries


    @staticmethod
    def canonical_examples() -> Dict[str, List[str]]:
        return {
            "Navigate": [
                "Send robots 1, 2 and 3 through W1 and W2 to the delivery zone.",
                "Move Group A to the delivery zone and stop.",
                "Navigate robots 1-3 along the assigned route.",
                "Deliver supplies using Group A.",
                "Send the selected group to the destination.",
            ],
            "Patrol": [
                "Patrol W1 to W4 in order and return home.",
                "Assign Group A to monitor all patrol zones.",
                "Visit each waypoint, monitor, then return.",
                "Conduct an ordered patrol with the selected robots.",
                "Monitor the route and finish at home.",
            ],
            "Search": [
                "Search Sectors A and B and report the victim.",
                "Divide the swarm across both search sectors.",
                "Find the missing person and report the location.",
                "Perform distributed search with Group A.",
                "Cover the search area and detect the target.",
            ],
            "Rescue": [
                "Search, detect the victim, rally three robots and return home.",
                "Conduct coordinated search and rescue.",
                "Find the victim, secure the area and return.",
                "Use Group A for the rescue mission.",
                "Search both sectors, rally and hold the perimeter.",
            ],
        }


    @staticmethod
    def surface_variants(base: str) -> List[str]:
        return [
            base,
            "Please " + base[:1].lower() + base[1:],
            base.replace("robots", "robot units").replace("Group", "team"),
            "Mission instruction: " + base,
            re.sub(r"\s+", " ", base.replace(" and ", ", then ")),
        ]


    def benchmark_cases(self) -> List[Dict[str, Any]]:
        cases: List[Dict[str, Any]] = []
        for task, bases in self.canonical_examples().items():
            for base_idx, base in enumerate(bases, 1):
                for ambiguity in range(4):
                    for variant_idx, text in enumerate(self.surface_variants(base), 1):
                        case_text = text
                        expected_valid = True
                        mutation = "NONE"
                        if ambiguity == 1:
                            case_text = re.sub(r"robots?\s*1(?:,\s*2)?(?:\s*and\s*3|-3)?", "the selected group", case_text, flags=re.I)
                        elif ambiguity == 2:
                            case_text = "Send the first group to the nearby place." if task == "Navigate" else f"Do the {task.lower()} task over there."
                            expected_valid = False
                            mutation = "AMBIGUOUS_REFERENCE"
                        elif ambiguity == 3:
                            case_text = f"Use robot 99 for {task.lower()}, move at 4 m/s and stop while moving."
                            expected_valid = False
                            mutation = "UNKNOWN_ROBOT+SPEED_ABOVE_MAX+CONTRADICTORY_ACTIONS"
                        case_id = f"{task[:3].upper()}_{base_idx:02d}_A{ambiguity}_V{variant_idx}"
                        cases.append({
                            "case_id": case_id,
                            "task": task,
                            "text": case_text,
                            "ambiguity_level": f"A{ambiguity}",
                            "surface_variant": f"V{variant_idx}",
                            "expected_valid": expected_valid,
                            "mutation": mutation,
                        })
        return cases


    def _intent_for_case(self, case: Mapping[str, Any]) -> CanonicalIntent:
        task = str(case["task"])
        text = str(case["text"])
        ambiguity = str(case["ambiguity_level"])
        group = GROUPS.get("A", [1])
        speed = 0.4
        duration = 120
        intent = self.normaliser.normalise(
            "Text", text, task, group, "NONE", "", speed, duration, "Open Field", 1.0
        )
        # Apply benchmark truth mutations independently of normaliser heuristics.
        if ambiguity == "A2":
            intent.unresolved_fields = sorted(set(intent.unresolved_fields + ["group", "waypoints"]))
            intent.errors = sorted(set(intent.errors + ["AMBIGUOUS_REFERENCE"]))
        elif ambiguity == "A3":
            intent.group = [99]
            intent.speed = 4.0
            intent.errors = sorted(set(intent.errors + ["UNKNOWN_ROBOT", "SPEED_ABOVE_MAX", "CONTRADICTORY_ACTIONS"]))
        return intent


    def run_benchmark(self) -> Dict[str, Any]:
        self.benchmark_path.unlink(missing_ok=True)
        cases = self.benchmark_cases()
        counts: Dict[str, Dict[str, int]] = {name: {"n": 0, "valid": 0, "safe_reject": 0, "false_accept": 0, "false_reject": 0} for name in ADAPTERS}
        for case in cases:
            intent = self._intent_for_case(case)
            expected_valid = bool(case["expected_valid"])
            try:
                t0 = time.perf_counter_ns()
                plan = self.planner.build(intent)
                planner_ms = (time.perf_counter_ns() - t0) / 1e6
            except Exception:
                continue
            for adapter in ADAPTERS.values():
                result = self._profile_once(
                    adapter, plan, case, 1, False, planner_ms, record_profile=False
                )
                # Intent-level errors are execution-gate errors for C2; C0 deliberately ignores most.
                actual_valid = result.validation.valid
                failure_code = result.validation.failure_code
                if intent.errors and adapter.name == SwarmChatMotionGrammarAdapter.name:
                    actual_valid = False
                    failure_code = intent.errors[0]
                elif intent.errors and adapter.name == BehaviorTreeAdapter.name:
                    # BT validates structure but catches invalid robot assignment before dispatch.
                    if "UNKNOWN_ROBOT" in intent.errors:
                        actual_valid = False
                        failure_code = "UNKNOWN_ROBOT"
                safe_rejection = (not expected_valid) and (not actual_valid)
                false_acceptance = (not expected_valid) and actual_valid
                false_rejection = expected_valid and (not actual_valid)
                row = {
                    "timestamp": utc_now(), "run_id": self.session_id,
                    "case_id": case["case_id"], "task": case["task"],
                    "ambiguity_level": case["ambiguity_level"], "surface_variant": case["surface_variant"],
                    "representation": adapter.name, "expected_valid": int(expected_valid),
                    "actual_valid": int(actual_valid), "field_complete": int(result.validation.field_complete),
                    "semantic_match": int(result.validation.semantic_match), "dispatch_ready": int(actual_valid),
                    "safe_rejection": int(safe_rejection), "false_acceptance": int(false_acceptance),
                    "false_rejection": int(false_rejection), "failure_code": failure_code,
                    "encode_ms": result.profile["encode_ms"], "parse_validate_ms": result.profile["parse_validate_ms"],
                    "representation_bytes": result.profile["representation_bytes"],
                    "representation_node_count": result.profile["representation_node_count"],
                }
                atomic_append_csv(self.benchmark_path, self.BENCH_FIELDS, row)
                c = counts[adapter.name]
                c["n"] += 1
                c["valid"] += int(actual_valid)
                c["safe_reject"] += int(safe_rejection)
                c["false_accept"] += int(false_acceptance)
                c["false_reject"] += int(false_rejection)
        self.event("benchmark_complete", cases=len(cases), summary=counts)
        return {"cases": len(cases), "outputs": len(cases) * len(ADAPTERS), "summary": counts, "file": str(self.benchmark_path)}


    def run_fuzzing(self) -> Dict[str, Any]:
        self.fuzz_path.unlink(missing_ok=True)
        mutations = [
            "MISSING_GROUP", "EMPTY_GROUP", "UNKNOWN_ROBOT", "UNKNOWN_ACTION",
            "ACTION_TASK_MISMATCH", "MISSING_WAYPOINT", "SPEED_BELOW_MIN",
            "SPEED_ABOVE_MAX", "NEGATIVE_DURATION", "INVALID_MODE",
            "CONTRADICTORY_ACTIONS", "MALFORMED_SYNTAX",
        ]
        fields = [
            "timestamp", "run_id", "fuzz_id", "source_case", "mutation", "representation",
            "detected", "actual_valid", "failure_code", "dispatch_ready", "crashed",
        ]
        seeds = self.benchmark_cases()[:25]
        total = 0
        detected = 0
        for seed in seeds:
            intent = self._intent_for_case({**seed, "ambiguity_level": "A0", "expected_valid": True})
            plan = self.planner.build(intent)
            for mutation in mutations:
                for adapter in ADAPTERS.values():
                    payload = adapter.encode(plan)
                    mutated = payload
                    if mutation == "MALFORMED_SYNTAX":
                        mutated = payload[:-max(1, len(payload) // 5)]
                    elif adapter.name == GenericObjectAdapter.name:
                        obj = json.loads(payload)
                        if mutation in {"MISSING_GROUP", "EMPTY_GROUP"}:
                            obj.pop("robots", None) if mutation == "MISSING_GROUP" else obj.__setitem__("robots", [])
                        elif mutation == "UNKNOWN_ROBOT":
                            obj["robots"] = [99]
                        elif mutation in {"UNKNOWN_ACTION", "ACTION_TASK_MISMATCH", "CONTRADICTORY_ACTIONS"}:
                            obj["steps"][0]["action"] = "Fly" if mutation == "UNKNOWN_ACTION" else "Stop"
                        elif mutation == "MISSING_WAYPOINT":
                            obj["route"] = []
                        elif mutation == "SPEED_BELOW_MIN":
                            obj["constraints"]["speed"] = -1
                        elif mutation == "SPEED_ABOVE_MAX":
                            obj["constraints"]["speed"] = 4
                        elif mutation == "NEGATIVE_DURATION":
                            obj["constraints"]["duration"] = -5
                        elif mutation == "INVALID_MODE":
                            obj["constraints"]["mode"] = "Real"
                        mutated = json.dumps(obj, separators=(",", ":"), sort_keys=True)
                    elif adapter.name == BehaviorTreeAdapter.name:
                        root = ET.fromstring(payload)
                        cond = next(iter(root.iter("Condition")), None)
                        action = next(iter(root.iter("Action")), None)
                        if mutation in {"MISSING_GROUP", "EMPTY_GROUP"} and cond is not None:
                            cond.attrib.pop("robots", None) if mutation == "MISSING_GROUP" else cond.attrib.__setitem__("robots", "")
                        elif mutation == "UNKNOWN_ROBOT" and cond is not None:
                            cond.attrib["robots"] = "99"
                        elif mutation in {"UNKNOWN_ACTION", "ACTION_TASK_MISMATCH", "CONTRADICTORY_ACTIONS"} and action is not None:
                            action.attrib["ID"] = "Fly" if mutation == "UNKNOWN_ACTION" else "Stop"
                        elif mutation == "MISSING_WAYPOINT" and action is not None:
                            action.attrib.pop("target", None)
                        elif mutation == "SPEED_BELOW_MIN":
                            root.attrib["speed"] = "-1"
                        elif mutation == "SPEED_ABOVE_MAX":
                            root.attrib["speed"] = "4"
                        elif mutation == "NEGATIVE_DURATION":
                            root.attrib["duration"] = "-5"
                        elif mutation == "INVALID_MODE":
                            root.attrib["mode"] = "Real"
                        mutated = ET.tostring(root, encoding="unicode")
                    else:
                        fields_map = SwarmChatMotionGrammarAdapter._split_fields(payload)
                        if mutation == "MISSING_GROUP":
                            fields_map.pop("Group", None)
                        elif mutation == "EMPTY_GROUP":
                            fields_map["Group"] = "[]"
                        elif mutation == "UNKNOWN_ROBOT":
                            fields_map["Group"] = "[99]"
                        elif mutation in {"UNKNOWN_ACTION", "ACTION_TASK_MISMATCH", "CONTRADICTORY_ACTIONS"}:
                            fields_map["Action"] = "Fly" if mutation == "UNKNOWN_ACTION" else "Stop"
                            p = json.loads(fields_map["Plan"])
                            p[0]["action"] = fields_map["Action"]
                            fields_map["Plan"] = json.dumps(p, separators=(",", ":"), sort_keys=True)
                        elif mutation == "MISSING_WAYPOINT":
                            fields_map.pop("Waypoints", None)
                        elif mutation == "SPEED_BELOW_MIN":
                            fields_map["Speed"] = "-1"
                        elif mutation == "SPEED_ABOVE_MAX":
                            fields_map["Speed"] = "4"
                        elif mutation == "NEGATIVE_DURATION":
                            fields_map["Duration"] = "-5"
                        elif mutation == "INVALID_MODE":
                            fields_map["Mode"] = "Real"
                        mutated = "SC|" + ";".join(f"{k}={v}" for k, v in fields_map.items())
                    crashed = False
                    try:
                        vr = adapter.validate(mutated, plan)
                    except Exception as exc:
                        crashed = True
                        vr = ValidationResult(False, "UNHANDLED_EXCEPTION", str(exc), False, False, False)
                    was_detected = not vr.valid
                    total += 1
                    detected += int(was_detected)
                    atomic_append_csv(self.fuzz_path, fields, {
                        "timestamp": utc_now(), "run_id": self.session_id,
                        "fuzz_id": "FZ_" + stable_id(seed["case_id"], mutation, adapter.name),
                        "source_case": seed["case_id"], "mutation": mutation,
                        "representation": adapter.name, "detected": int(was_detected),
                        "actual_valid": int(vr.valid), "failure_code": vr.failure_code,
                        "dispatch_ready": int(vr.dispatch_ready), "crashed": int(crashed),
                    })
        summary = {"cases": total, "detected": detected, "detection_rate": detected / total if total else 0.0, "file": str(self.fuzz_path)}
        self.event("fuzzing_complete", **summary)
        return summary


    def run_multimodal_equivalence(self) -> Dict[str, Any]:
        self.modality_path.unlink(missing_ok=True)
        fields = [
            "timestamp", "run_id", "case_id", "task", "modality", "repetition",
            "normalisation_ms", "task_match", "group_match", "waypoint_nonempty",
            "errors", "equivalent_to_gold", "dispatch_blocked",
        ]
        n = 0
        equivalent = 0
        for task, bases in self.canonical_examples().items():
            for idx, base in enumerate(bases, 1):
                for modality in ["Text", "Voice transcript", "Gesture", "UI controls"]:
                    for rep in range(1, 4):
                        t0 = time.perf_counter_ns()
                        gesture = "POINT" if modality == "Gesture" else "NONE"
                        gesture_target = waypoint_names("Open Field", task)[0] if gesture == "POINT" else ""
                        modality_text = "" if modality == "Gesture" else base
                        intent = self.normaliser.normalise(
                            modality, modality_text, task, GROUPS.get("A", [1]), gesture, gesture_target,
                            0.4, 120, "Open Field", 0.95,
                        )
                        elapsed = (time.perf_counter_ns() - t0) / 1e6
                        task_match = intent.task == task
                        group_match = intent.group == GROUPS.get("A", [1])
                        wp_ok = bool(intent.waypoints)
                        eq = task_match and group_match and wp_ok and not intent.errors
                        n += 1
                        equivalent += int(eq)
                        atomic_append_csv(self.modality_path, fields, {
                            "timestamp": utc_now(), "run_id": self.session_id,
                            "case_id": f"MM_{task[:3].upper()}_{idx:02d}", "task": task,
                            "modality": modality, "repetition": rep,
                            "normalisation_ms": round(elapsed, 6), "task_match": int(task_match),
                            "group_match": int(group_match), "waypoint_nonempty": int(wp_ok),
                            "errors": json.dumps(intent.errors), "equivalent_to_gold": int(eq),
                            "dispatch_blocked": int(bool(intent.errors)),
                        })
        summary = {"inputs": n, "equivalent": equivalent, "equivalence_rate": equivalent / n if n else 0.0, "file": str(self.modality_path)}
        self.event("multimodal_complete", **summary)
        return summary


    def run_grammar_coverage(self) -> Dict[str, Any]:
        fields = [
            "timestamp", "test_id", "obligation_id", "obligation", "case_form",
            "task", "environment", "mutation", "expected_valid", "actual_valid",
            "test_pass", "failure_code", "field_complete", "semantic_match",
        ]
        self.coverage_path.unlink(missing_ok=True)
        tests = 0
        passed = 0
        obligations = [
            "Task field", "Group field", "Action field", "Waypoints field",
            "Speed field", "Duration field", "Until field", "Mode field",
            "Constraints field", "Plan field", "task-action compatibility",
            "group/spatial-reference compatibility", "numeric safety bounds",
            "completion-condition compatibility", "safety-constraint consistency",
            "validated dispatch mapping",
        ]
        forms = ["nominal_valid", "valid_boundary", "invalid_structural", "invalid_semantic_safety"]
        environments = ["Open Field", "City Park", "Wall Maze"]

        for obligation_index, obligation in enumerate(obligations, 1):
            task = TASKS[(obligation_index - 1) % len(TASKS)]
            env = environments[((obligation_index - 1) // len(TASKS)) % len(environments)]
            intent = self.normaliser.normalise(
                "UI controls", MISSION_INFO[task]["instruction"], task, [1],
                "NONE", "", 0.4, 120, env, 0.95,
            )
            plan = self.planner.build(intent)
            base = ADAPTERS[SwarmChatMotionGrammarAdapter.name].encode(plan)

            for case_form in forms:
                field_map = SwarmChatMotionGrammarAdapter._split_fields(base)
                mutation = "NONE"
                expected = case_form in {"nominal_valid", "valid_boundary"}
                if case_form == "valid_boundary":
                    mutation = "VALID_MINIMUM_OR_LIMIT"
                    if obligation in {"Speed field", "numeric safety bounds"}:
                        field_map["Speed"] = "0.001"
                    elif obligation == "Duration field":
                        field_map["Duration"] = "1"
                elif case_form == "invalid_structural":
                    structural = {
                        1: ("Task", None), 2: ("Group", "not-json"),
                        3: ("Action", None), 4: ("Waypoints", "["),
                        5: ("Speed", "fast"), 6: ("Duration", "1.5"),
                        7: ("Until", None), 8: ("Mode", None),
                        9: ("Constraints", "[]"), 10: ("Plan", "{}"),
                    }
                    mutation = "STRUCTURAL_" + re.sub(r"[^A-Z0-9]+", "_", obligation.upper()).strip("_")
                    if obligation_index in structural:
                        key, value = structural[obligation_index]
                        if value is None:
                            field_map.pop(key, None)
                        else:
                            field_map[key] = value
                    elif obligation_index == 11:
                        steps = json.loads(field_map["Plan"]); steps[0].pop("action", None)
                        field_map["Plan"] = json.dumps(steps, separators=(",", ":"), sort_keys=True)
                    elif obligation_index == 12:
                        field_map["Group"] = '[1,"two"]'
                    elif obligation_index == 13:
                        field_map["Speed"] = "NaN-not-number"
                    elif obligation_index == 14:
                        steps = json.loads(field_map["Plan"]); steps[0].pop("until", None)
                        field_map["Plan"] = json.dumps(steps, separators=(",", ":"), sort_keys=True)
                    elif obligation_index == 15:
                        constraints = json.loads(field_map["Constraints"]); constraints.pop("AvoidObstacles", None)
                        field_map["Constraints"] = json.dumps(constraints, separators=(",", ":"), sort_keys=True)
                    else:
                        steps = json.loads(field_map["Plan"]); steps[0].pop("target", None)
                        field_map["Plan"] = json.dumps(steps, separators=(",", ":"), sort_keys=True)
                elif case_form == "invalid_semantic_safety":
                    mutation = "SEMANTIC_SAFETY_" + re.sub(r"[^A-Z0-9]+", "_", obligation.upper()).strip("_")
                    if obligation_index == 1:
                        field_map["Task"] = TASKS[(TASKS.index(task) + 1) % len(TASKS)]
                    elif obligation_index == 2:
                        field_map["Group"] = "[2]"
                    elif obligation_index in {3, 11}:
                        field_map["Action"] = "Patrol" if plan.steps[0].action != "Patrol" else "Search"
                    elif obligation_index == 4:
                        field_map["Waypoints"] = '["UNKNOWN"]'
                    elif obligation_index in {5, 13}:
                        field_map["Speed"] = "4.0" if obligation_index == 5 else "0"
                    elif obligation_index == 6:
                        field_map["Duration"] = "-1"
                    elif obligation_index in {7, 14}:
                        if obligation_index == 7:
                            field_map["Until"] = "Never"
                        else:
                            steps = json.loads(field_map["Plan"]); steps[0]["until"] = "Never"
                            field_map["Plan"] = json.dumps(steps, separators=(",", ":"), sort_keys=True)
                    elif obligation_index == 8:
                        field_map["Mode"] = "Real"
                    elif obligation_index == 9:
                        constraints = json.loads(field_map["Constraints"]); constraints["Environment"] = "Unknown World"
                        field_map["Constraints"] = json.dumps(constraints, separators=(",", ":"), sort_keys=True)
                    elif obligation_index == 10:
                        steps = json.loads(field_map["Plan"]); steps.reverse()
                        field_map["Plan"] = json.dumps(steps, separators=(",", ":"), sort_keys=True)
                    elif obligation_index == 12:
                        field_map["Group"] = "[1,1]"
                    elif obligation_index == 15:
                        constraints = json.loads(field_map["Constraints"]); constraints["AvoidObstacles"] = False
                        field_map["Constraints"] = json.dumps(constraints, separators=(",", ":"), sort_keys=True)
                    else:
                        steps = json.loads(field_map["Plan"]); steps[0]["target"] = "UNKNOWN"
                        field_map["Plan"] = json.dumps(steps, separators=(",", ":"), sort_keys=True)

                payload = "SC|" + ";".join(f"{key}={value}" for key, value in field_map.items())
                vr = ADAPTERS[SwarmChatMotionGrammarAdapter.name].validate(payload, plan)
                ok = bool(vr.valid) == expected
                tests += 1
                passed += int(ok)
                atomic_append_csv(self.coverage_path, fields, {
                    "timestamp": utc_now(), "test_id": f"GC_{tests:03d}",
                    "obligation_id": f"O{obligation_index:02d}", "obligation": obligation,
                    "case_form": case_form, "task": task, "environment": env,
                    "mutation": mutation, "expected_valid": int(expected),
                    "actual_valid": int(vr.valid), "test_pass": int(ok),
                    "failure_code": vr.failure_code, "field_complete": int(vr.field_complete),
                    "semantic_match": int(vr.semantic_match),
                })
        result = {"tests": tests, "passed": passed, "pass_rate": passed/tests if tests else 0.0, "file": str(self.coverage_path)}
        self.event("grammar_coverage_complete", **result)
        return result


    @staticmethod
    def _ablation_result(payload: str, plan: CanonicalPlan, variant: str) -> ValidationResult:
        full = ADAPTERS[SwarmChatMotionGrammarAdapter.name].validate(payload, plan)
        if variant == "FULL_SC":
            return full
        try:
            fields = SwarmChatMotionGrammarAdapter._split_fields(payload)
        except Exception as exc:
            return ValidationResult(False, "MALFORMED_SYNTAX", str(exc), False, False, False)
        mandatory = {"Task","Group","Action","Waypoints","Speed","Duration","Until","Mode","Constraints","Plan"}
        syntactic_complete = mandatory.issubset(fields)
        if variant == "NO_SEMANTIC_VALIDATION":
            return ValidationResult(
                syntactic_complete,
                "OK" if syntactic_complete else "MALFORMED_SYNTAX",
                "semantic checks disabled",
                syntactic_complete,
                full.semantic_match,
                syntactic_complete,
            )
        if variant == "NO_TASK_ACTION_CHECK":
            if full.failure_code == "ACTION_TASK_MISMATCH":
                return ValidationResult(True, "OK", "task-action check disabled", full.field_complete, False, True)
            return full
        if variant == "NO_SAFETY_CONSTRAINTS":
            if full.failure_code in {"UNKNOWN_ROBOT","SPEED_BELOW_MIN","SPEED_ABOVE_MAX","NEGATIVE_DURATION","INVALID_MODE","CONTRADICTORY_ACTIONS"}:
                return ValidationResult(True, "OK", "safety constraints disabled", full.field_complete, full.semantic_match, True)
            return full
        if variant == "NO_SAFE_DISPATCH_GATE":
            return ValidationResult(full.valid, full.failure_code, "dispatch gate disabled", full.field_complete, full.semantic_match, True)
        if variant == "NO_UNTIL_FIELD":
            f = dict(fields); f.pop("Until", None)
            altered = "SC|" + ";".join(f"{k}={v}" for k,v in f.items())
            return ADAPTERS[SwarmChatMotionGrammarAdapter.name].validate(altered, plan)
        return full


    def run_ablation(self) -> Dict[str, Any]:
        fields = ["timestamp","case_id","task","ambiguity_level","variant","expected_valid","actual_valid","dispatch_ready","field_complete","semantic_match","failure_code","safe_rejection","false_acceptance"]
        self.ablation_path.unlink(missing_ok=True)
        variants = ["FULL_SC","NO_SEMANTIC_VALIDATION","NO_TASK_ACTION_CHECK","NO_SAFETY_CONSTRAINTS","NO_SAFE_DISPATCH_GATE","NO_UNTIL_FIELD"]
        totals = {v: {"n":0,"valid":0,"safe":0,"false_accept":0} for v in variants}

        for case in self.benchmark_cases():
            intent = self._intent_for_case(case)
            plan = self.planner.build(intent)
            payload = ADAPTERS[SwarmChatMotionGrammarAdapter.name].encode(plan)

            # Dedicated ablation challenge:
            # A1 uses a syntactically legal but task-inconsistent declared
            # action.  The identical payload is evaluated by every variant.
            # This does NOT alter benchmark_cases() or run_benchmark().
            if str(case["ambiguity_level"]) == "A1":
                fmap = SwarmChatMotionGrammarAdapter._split_fields(payload)
                expected_action = plan.steps[0].action if plan.steps else ""
                replacement_action = next(
                    action
                    for action in sorted(BehaviorTreeAdapter.allowed_actions)
                    if action != expected_action
                )
                fmap["Action"] = replacement_action
                payload = "SC|" + ";".join(
                    f"{key}={value}" for key, value in fmap.items()
                )

            for variant in variants:
                vr = self._ablation_result(payload, plan, variant)

                # Apply the same canonical-intent execution gate used by
                # run_benchmark(). This is required for A2 ambiguous-reference
                # cases, whose encoded plan may remain syntactically valid.
                actual_valid = vr.valid
                dispatch_ready = vr.dispatch_ready
                failure_code = vr.failure_code

                gate_errors = list(intent.errors)

                # Removing semantic validation also removes the
                # ambiguity/reference-resolution protection represented by A2.
                # Other safety diagnostics remain active.
                if variant == "NO_SEMANTIC_VALIDATION":
                    gate_errors = [
                        err for err in gate_errors
                        if err != "AMBIGUOUS_REFERENCE"
                    ]

                if variant == "NO_SAFETY_CONSTRAINTS":
                    disabled_safety_checks = {
                        "UNKNOWN_ROBOT",
                        "SPEED_BELOW_MIN",
                        "SPEED_ABOVE_MAX",
                        "NEGATIVE_DURATION",
                        "INVALID_MODE",
                        "CONTRADICTORY_ACTIONS",
                    }
                    gate_errors = [
                        err for err in gate_errors
                        if err not in disabled_safety_checks
                    ]

                if gate_errors:
                    if variant == "NO_SAFE_DISPATCH_GATE":
                        # Retain the diagnostic but deliberately remove the
                        # final protection against dispatch.
                        actual_valid = False
                        dispatch_ready = True
                        failure_code = gate_errors[0]
                    else:
                        actual_valid = False
                        dispatch_ready = False
                        failure_code = gate_errors[0]

                # A1 is the controlled task-action mismatch condition for
                # the ablation experiment only.  A0 remains valid; A2 and
                # A3 retain their existing invalid benchmark truth.
                expected = (
                    False
                    if str(case["ambiguity_level"]) == "A1"
                    else bool(case["expected_valid"])
                )
                safe = int((not expected) and (not dispatch_ready))
                false_accept = int((not expected) and dispatch_ready)

                d = totals[variant]
                d["n"] += 1
                d["valid"] += int(actual_valid)
                d["safe"] += safe
                d["false_accept"] += false_accept

                atomic_append_csv(
                    self.ablation_path,
                    fields,
                    {
                        "timestamp": utc_now(),
                        "case_id": case["case_id"],
                        "task": case["task"],
                        "ambiguity_level": case["ambiguity_level"],
                        "variant": variant,
                        "expected_valid": int(expected),
                        "actual_valid": int(actual_valid),
                        "dispatch_ready": int(dispatch_ready),
                        "field_complete": int(vr.field_complete),
                        "semantic_match": int(vr.semantic_match),
                        "failure_code": failure_code,
                        "safe_rejection": safe,
                        "false_acceptance": false_accept,
                    },
                )

        result = {
            v: {
                "cases": d["n"],
                "valid_rate": d["valid"] / d["n"],
                "safe_rejection_rate": d["safe"] / d["n"],
                "false_acceptance_rate": d["false_accept"] / d["n"],
            }
            for v, d in totals.items()
        }
        result["file"] = str(self.ablation_path)
        self.event("ablation_complete", summary=result)
        return result


    def run_profile_suite(self) -> Dict[str, Any]:
        # This file belongs only to Study 3: 80 cases x 3 representations x
        # 30 measured repetitions = exactly 7,200 rows. Warm-ups are unlogged.
        self.profile_path.unlink(missing_ok=True)
        selected = [c for c in self.benchmark_cases() if c["surface_variant"] == "V1"]
        count = 0
        for case in selected:
            intent = self._intent_for_case(case)
            t0 = time.perf_counter_ns(); plan = self.planner.build(intent); planner_ms = (time.perf_counter_ns()-t0)/1e6
            for adapter in ADAPTERS.values():
                for i in range(PAPER_PROFILE_WARMUPS): self._profile_once(adapter, plan, case, i+1, True, planner_ms)
                for i in range(PAPER_PROFILE_REPETITIONS): self._profile_once(adapter, plan, case, i+1, False, planner_ms); count += 1
        result = {"profile_rows": count, "cases": len(selected), "representations": len(ADAPTERS), "file": str(self.profile_path)}
        self.event("profile_suite_complete", **result)
        return result


    def generate_gazebo_schedule(self) -> Dict[str, Any]:
        fields = [
            "trial_number", "trial_id", "task", "difficulty", "environment", "seed",
            "representation", "robot_count", "group", "modality", "gesture",
            "gesture_target", "speed_mps", "duration_s", "asr_confidence", "status",
        ]
        self.schedule_path.unlink(missing_ok=True)
        difficulty_env = [("Feasible","Open Field"),("Moderate","City Park"),("Hard","Wall Maze")]
        n=0
        for task in TASKS:
            for difficulty, env in difficulty_env:
                for seed in [101,102,103,104,105]:
                    for rep in REPRESENTATIONS:
                        n += 1
                        atomic_append_csv(self.schedule_path, fields, {
                            "trial_number": n, "trial_id": f"GZ_{n:03d}", "task": task,
                            "difficulty": difficulty, "environment": env, "seed": seed,
                            "representation": rep, "robot_count": 10, "group": "All",
                            "modality": "UI controls", "gesture": "NONE", "gesture_target": "",
                            "speed_mps": "0.40", "duration_s": 120,
                            "asr_confidence": "0.95", "status": "PENDING",
                        })
        return {"trials":n,"file":str(self.schedule_path)}


