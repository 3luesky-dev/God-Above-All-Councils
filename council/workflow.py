"""Pure, evidence-based lifecycle gates for the trusted Council coordinator.

The registry owns tasks, actors, leases and mutations. This module assesses
evidence supplied by that coordinator; it neither authenticates actors nor
executes commands, accepts a release, or grants authority to deploy.
"""
import re

from .schema import SOFTWARE_KINDS, normalize_kind

# stage: (responsible role, acceptable evidence kinds)
GATES = {
    "requirements": ("owner", {"decision"}),
    "design": ("architect", {"design"}),
    "implementation": ("implementer", {"artifact"}),
    "automated_verification": ("software_quality", {"automated_test", "runtime_test"}),
    "independent_review": ("reviewer", {"review"}),
    "ux": ("ui_ux", {"ui_test", "human_test"}),
    "ordinary_user": ("ordinary_user", {"first_use", "human_test"}),
    "security": ("cybersecurity", {"security_review", "security_test"}),
    "documentation": ("documentation", {"documentation"}),
    "git_hygiene": ("implementer", {"git_check"}),
    "release_handoff": ("executive_leader", {"handoff"}),
}
# These criteria guide the coordinator's evidence review; a string verdict alone
# cannot prove them. References must be independently inspected where applicable.
CRITERIA = {
    "requirements": "Approved objective, scope, success criteria and unresolved decisions",
    "design": "Appropriate architecture or interface, alternatives and constraints",
    "implementation": "Complete deliverable matching current requirements and scope",
    "automated_verification": "Actual test execution, concrete assertions, failures and limitations",
    "independent_review": "Independent review of the exact candidate with material findings resolved",
    "ux": "Visual and interaction checks across relevant targets; not just overflow checks",
    "ordinary_user": "First-use task and observed friction, AI role distinguished from human testing",
    "security": "Relevant threat and permission review, risk and negative-case evidence",
    "documentation": "Start-from-zero guide: purpose, use, setup, operation, architecture and recovery where relevant",
    "git_hygiene": "Exact candidate, intended branch, no unintended changes or secrets, coherent commits",
    "release_handoff": "Exact candidate and evidence, remaining risks, recovery and next owner decision",
}
INDEPENDENT = {"independent_review", "ux", "ordinary_user", "security"}
SHA = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")


def _applicability(project):
    kind = normalize_kind(project.get("kind"))
    if kind is None:
        raise ValueError("Unknown project kind")
    for field in ("complex", "ui", "security", "runtime_required", "user_facing"):
        if field in project and type(project[field]) is not bool:
            raise ValueError(f"{field} must be boolean")
    if "existing" in project and not isinstance(project["existing"], (bool, str, dict)):
        raise ValueError("existing must describe whether or what project exists")
    software = kind in SOFTWARE_KINDS
    ui = project.get("ui", kind in {"web", "app"})
    user_facing = project.get("user_facing", ui or kind == "cli")
    enabled = {
        "requirements": True,
        "design": ui or project.get("complex", False),
        "implementation": True,
        "automated_verification": software or project.get("runtime_required", False),
        "independent_review": True,
        "ux": ui,
        "ordinary_user": user_facing,
        "security": software or project.get("security", False),
        "documentation": True,
        "git_hygiene": True,
        "release_handoff": True,
    }
    reasons = {
        "design": "No complex design or user interface in scope",
        "automated_verification": "Non-software deliverable without a runtime requirement",
        "ux": "No user interface in scope",
        "ordinary_user": "No first-use interaction or user-facing workflow in scope",
        "security": "Non-software deliverable without security-sensitive scope",
    }
    return enabled, {stage: reasons[stage] for stage, required in enabled.items() if not required}


def required_stages(project: dict) -> list[str]:
    """Return applicable gate keys in dependency order; not task-state transitions."""
    enabled, _ = _applicability(project)
    return [stage for stage in GATES if enabled[stage]]


def evaluate_gate(stage: str, evidence: dict, project: dict) -> dict:
    """Assess the stage and its applicable prerequisites at one version/commit.

    Project fields: kind, version (positive int), commit (full lowercase SHA),
    actor (implementation author), and optional boolean applicability fields
    (complex, ui, security, runtime_required, user_facing). Existing may describe the current project.
    Evidence maps stage to {version, commit, actor, kind, ref, status}.
    ref must name a concrete receipt/artifact, not merely say "passed".
    Actors and references must be verified by the coordinator upstream.
    """
    try:
        stages = required_stages(project)
        _, skipped = _applicability(project)
    except (AttributeError, ValueError):
        return {"status": "hold", "stage": stage, "next": "requirements", "role": "owner",
                "reason": "Invalid project kind or applicability flags", "skipped": {}}

    def result(status, next_stage, reason):
        return {
            "status": status,
            "stage": stage,
            "next": next_stage,
            "role": GATES[next_stage][0] if next_stage in GATES else "owner",
            "reason": reason,
            "criteria": CRITERIA.get(next_stage or stage),
            "skipped": skipped,
        }

    if stage not in GATES:
        return result("hold", None, "Unknown stage")
    version, commit, author = project.get("version"), project.get("commit"), project.get("actor")
    if (type(version) is not int or version < 1 or not isinstance(commit, str)
            or not SHA.fullmatch(commit) or not isinstance(author, str) or not author.strip()):
        return result("missing", stages[0], "Current version, full commit SHA and implementation author required")

    # Evaluate prerequisite gates as well; later success cannot hide stale evidence.
    target_index = list(GATES).index(stage)
    for gate in stages:
        if list(GATES).index(gate) > target_index:
            break
        item = evidence.get(gate) if isinstance(evidence, dict) else None
        if item is None:
            return result("missing", gate, f"Missing {gate} evidence")
        if not isinstance(item, dict):
            return result("hold", gate, f"Invalid {gate} evidence")
        if type(item.get("version")) is not int or item["version"] != version or item.get("commit") != commit:
            return result("hold", gate, f"Stale or unmatched {gate} evidence")
        actor, ref = item.get("actor"), item.get("ref")
        if (not isinstance(actor, str) or not actor.strip() or not isinstance(ref, str)
                or not ref.strip() or ref.strip().lower() in {"pass", "passed", "ok", "done", "success"}):
            return result("missing", gate, f"Actor and evidence reference required for {gate}")
        if gate == "implementation" and actor != author:
            return result("hold", gate, "Implementation evidence author differs from project author")
        if gate in INDEPENDENT and actor.strip() == author.strip():
            return result("hold", gate, f"Self-approval is not independent: {gate}")
        if not isinstance(item.get("kind"), str) or item["kind"] not in GATES[gate][1]:
            return result("hold", gate, f"Wrong evidence kind for {gate}")
        if gate == "automated_verification" and project.get("runtime_required", False) and item["kind"] != "runtime_test":
            return result("hold", gate, "Runtime evidence required")
        if item.get("status") != "pass":
            return result("hold", gate, f"{gate} has no passing verdict")
    next_stage = next((gate for gate in stages if list(GATES).index(gate) > target_index), None)
    reason = skipped.get(stage, "All applicable prerequisites and this gate have passing evidence")
    if next_stage is None:
        reason += "; owner release decision remains separate"
    return result("pass", next_stage, reason)
