"""Offline, advisory routing; the host retains execution and model policy."""
from __future__ import annotations

import re
from math import isfinite
from collections.abc import Mapping

from .schema import SOFTWARE_KINDS, normalize_kind


def _items(value):
    if isinstance(value, (list, tuple)):
        return value
    return [value] if value is not None else []


def _label(value):
    if isinstance(value, str) and value.strip() and value.strip().casefold() not in {
            "unknown", "skip", "not sure", "unsure", "tidak tahu", "belum tahu", "lewati", "?", "n/a"}:
        return value.strip()
    return "unknown"


def _zero(value):
    if isinstance(value, Mapping):
        value = value.get("remaining")
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and value <= 0) or (isinstance(value, str) and value.strip().lower()
                               in {"0", "0%", "zero", "no budget", "exhausted", "none", "habis"})


def _lookup(value, name, *, shared_remaining=False):
    if isinstance(value, Mapping):
        if shared_remaining and "remaining" in value:
            return value
        return value.get(name, "unknown")
    return value


def _quota_state(value):
    if isinstance(value, Mapping):
        value = value.get("remaining")
    if type(value) in (int, float):
        return "reported" if (type(value) is int or isfinite(value)) and value >= 0 else "unknown"
    return "unknown" if _label(value) == "unknown" else "reported"


def _candidates(profile):
    # An explicitly exhausted shared allowance cannot authorize any dispatch.
    shared_quota = profile.get("quota")
    if _zero(shared_quota):
        return []
    output = []
    for item in _items(profile.get("ai")):
        info = item if isinstance(item, Mapping) else {"name": item}
        name = _label(info.get("name"))
        if name == "unknown" or any(row["ai"] == name for row in output):
            continue
        quota = info.get("quota", _lookup(shared_quota, name, shared_remaining=True))
        if info.get("available") is False or _zero(quota):
            continue
        model = info.get("model", _lookup(profile.get("model"), name))
        output.append({"ai": name, "model": _label(model),
                       "availability": "reported" if info.get("available") is True else "unverified",
                       "quota": _quota_state(quota)})
    return output


_DOMAINS = {
    "security": r"auth|authentication|authorization|permission|privacy|security|secret|credential|session",
    "payments": r"payment|checkout|invoice|wallet|refund|settlement",
    "frontend": r"frontend|ui|ux|visual|css|layout|responsive|accessibility",
    "backend": r"backend|api|database|migration|schema|query|concurrency",
    "deployment": r"deploy|release|infrastructure|hosting|backup|restore",
    "documentation": r"docs|documentation|readme|guide|copy",
}


def _domains(text):
    return [domain for domain, pattern in _DOMAINS.items()
            if re.search(r"\b(?:" + pattern + r")\b", text.lower())]



def recommend_stack(profile: dict, project: dict) -> dict:
    """Provisional technology fit, not an installation or deployment plan.

    "links" point to the supplied constraint fields, not external sources.
    These owner-reported facts must be verified before a material decision.
    """
    if not isinstance(profile, dict) or not isinstance(project, dict):
        raise TypeError("profile and project must be dictionaries")
    context = " ".join(str(project.get(k) or "") for k in ("goal", "kind", "deployment", "dependencies"))
    existing = project.get("existing")
    constraints = [f"profile.{k}" for k in ("experience", "device", "budget")
                   if profile.get(k) not in (None, "", "unknown")]
    constraints += [f"project.{k}" for k in ("goal", "kind", "existing", "deployment", "dependencies")
                    if project.get(k) not in (None, "", "unknown")]
    result = {"status": "provisional", "requires_owner_approval": True,
              "constraint_links": constraints, "candidates": [],
              "unknowns": ["Actual runtime and dependency availability",
                           "Budget/capacity for any proposed deployment; no prices inferred"]}
    software = bool(re.search(r"\b(software|website|web|app|application|dashboard|frontend|backend|api|bot|"
                              r"cli|script|automation|service|store|ecommerce|database|coding|programming|"
                              r"static|landing|saas|developer|code)\b", context, re.I))
    declared_kind = normalize_kind(project.get("kind"))
    software = software or declared_kind in SOFTWARE_KINDS
    documentation_only = declared_kind in {"documentation", "research"} or str(project.get("kind") or "").strip().lower() == "design review"
    if not software or documentation_only:
        result["status"] = "not_applicable" if context.strip() else "insufficient_context"
        result["requires_owner_approval"] = False
        return result
    deploy = project.get("deployment") or "Existing authorized environment, if verified"
    device = str(profile.get("device") or "")
    experience = str(profile.get("experience") or "")
    if re.search(r"\b(phone|mobile|hp|termux|android)\b", device, re.I):
        result["unknowns"].append("Remote or phone-compatible build/test access")
    if _zero(profile.get("budget")):
        result["unknowns"].append("Confirmed zero-incremental-cost environment; no provisioning")
    if existing and not (isinstance(existing, str) and existing.strip().casefold() in {"unknown", "skip", "none", "no", "false"}):
        known = dict(existing) if isinstance(existing, Mapping) else {"description": existing}
        result["candidates"].append({
            "name": "Retain existing stack where compatible",
            "language": known.get("language", "Inspect existing implementation"),
            "frontend": known.get("frontend", "Inspect existing implementation"),
            "backend": known.get("backend", "Inspect existing implementation"),
            "storage": known.get("storage", "Inspect existing implementation"),
            "deployment": known.get("deployment", deploy),
            "existing": known,
            "reason": "Avoid migration, retraining and new dependencies when existing behavior fits.",
            "tradeoff": "Existing limitations may remain; verify compatibility before preserving.",
            "constraint_links": constraints,
        })
        result["unknowns"].append("Existing stack inventory, suitability, and any migration blocker")
        return result

    def add(name, language, frontend, backend, storage, reason, tradeoff):
        result["candidates"].append({
            "name": name, "language": language, "frontend": frontend,
            "backend": backend, "storage": storage, "deployment": deploy,
            "reason": reason, "tradeoff": tradeoff, "constraint_links": constraints,
        })

    static = bool(re.search(r"\b(static|landing|portfolio|brochure)\b", context, re.I))
    dynamic = bool(re.search(r"\b(api|backend|login|auth|payments?|checkout|transactions?|accounts?|"
                              r"database|saas|multi-tenant|persistent|server)\b", context, re.I))
    cli = bool(re.search(r"\b(cli|script|automation)\b", context, re.I))
    browser = bool(re.search(r"\b(web|website|app|dashboard|frontend|static|landing|portfolio|brochure)\b", context, re.I))
    if (static or browser) and not dynamic and not re.search(r"\b(bot|store|ecommerce)\b", context, re.I):
        add("Static web", "HTML/CSS/JavaScript", "Browser-native HTML/CSS/JS", "None", "None",
            "Simple informational or client-side web project; minimal build and running cost.",
            "Not suitable for server authentication or shared persistent state.")
        if re.search(r"\b(interactive|complex|dashboard)\b", context, re.I):
            add("Component-based client", "TypeScript", "Component framework if available", "None", "None",
                "Organizes a larger interactive UI into reusable pieces.",
                "Adds build tooling and dependencies; no server without a separate requirement.")
    elif cli and not dynamic and not browser:
        add("Small local tool", "Python", "None", "None", "Files only if required",
            "Fits a straightforward script or CLI with little infrastructure.",
            "Requires a compatible Python runtime; concurrent jobs need explicit coordination.")
        if re.search(r"\b(go|golang)\b", experience, re.I):
            add("Compiled CLI", "Go", "None", "None", "Files only if required",
                "Uses reported Go experience and supports a single executable.",
                "Build and target-platform compatibility must be checked.")
    else:
        relational = bool(re.search(r"\b(payments?|checkout|transactions?|multi-tenant|concurrency|store|"
                                     r"ecommerce|production)\b", context, re.I))
        storage = "PostgreSQL, if transactional multi-user state is required" if relational else (
            "SQLite for single-process local state, if persistence is required")
        has_ui = browser or bool(re.search(r"\b(store|ecommerce|saas)\b", context, re.I))
        front = "HTML/CSS/JavaScript or a modest component UI" if has_ui else "None unless needed"
        prefer_js = bool(re.search(r"\b(javascript|typescript|node|react)\b", experience, re.I))
        prefer_go = bool(re.search(r"\b(go|golang)\b", experience, re.I))
        if prefer_go:
            add("Go service", "Go", front, "Go HTTP service", storage,
                "Uses reported Go experience; small self-contained server deployment.",
                "Runtime accessibility, libraries and data migration must be checked.")
        if prefer_js or not prefer_go:
            add("JavaScript/TypeScript service", "JavaScript or TypeScript", front,
                "Node.js HTTP service", storage,
                "One language across browser and server if a UI is required."
                if has_ui else "Fits an event-driven network service.",
                "Runtime and dependency maintenance required; verify resource use.")
        if len(result["candidates"]) < 2:
            add("Python service", "Python", "Server-rendered HTML or browser client" if has_ui else "None unless needed",
                "Python HTTP or bot service", storage,
                "Straightforward application logic and low entry barrier.",
                "Confirm dependency support and workload capacity; no concurrency guarantee.")
        if relational:
            result["unknowns"].append("Data consistency, authorization, and transaction/recovery requirements")
        else:
            result["unknowns"].append("Actual persistence and concurrency requirements; omit storage if unnecessary")
    return result


def recommend(profile: dict, project: dict, finding: dict | None = None) -> dict:
    """Return a proposed allocation, never an invocation or release approval.

    Profile values are self-reported; ai can be names or records with
    name/model/quota/available. A named AI is not an independent identity.
    No price, model capability, or available quota is inferred. The routine
    execution recommendation is distinct from the full release gate, which
    always requires independent review of the exact candidate.
    """
    if not isinstance(profile, dict) or not isinstance(project, dict):
        raise TypeError("profile and project must be dictionaries")
    if finding is not None and not isinstance(finding, dict):
        raise TypeError("finding must be a dictionary or None")
    candidates = _candidates(profile)
    project_text = " ".join(str(project.get(key) or "") for key in
                            ("goal", "kind", "existing", "deployment", "dependencies"))
    domains = _domains(project_text)
    risk_text = " ".join(str(project.get(key) or "") for key in ("goal", "kind", "deployment"))
    critical = project.get("security") is True or bool(set(domains) & {"security", "payments", "deployment"}) or bool(
        re.search(r"\b(production|live|critical)\b", risk_text, re.I))
    complex_project = critical or project.get("complex") is True or len(domains) >= 2 or len(_items(project.get("dependencies"))) > 1
    bug_domains = _domains(" ".join(str((finding or {}).get(key) or "") for key in
                                    ("domain", "title", "component", "summary")))
    target = bug_domains[0] if bug_domains else domains[0] if len(domains) == 1 else "integration"
    budget = profile.get("budget")
    spend_allowed = False
    budget_state = "no budget" if _zero(budget) else "unknown" if budget in (None, "", "unknown") else "reported"
    # A budget is a ceiling, not authorization to spend or to select a paid provider.
    assignments = []
    if candidates:
        assignments.append({"role": "lead", **candidates[0],
                            "scope": f"Own the {target} change; single writer",
                            "may_edit": True})
        if complex_project and len(candidates) > 1:
            assignments.append({"role": "independent_reviewer", **candidates[1],
                                "scope": "Read-only review and evidence; do not duplicate implementation",
                                "may_edit": False})
    independent_required = complex_project
    reviewer_assigned = any(a["role"] == "independent_reviewer" for a in assignments)
    device = _label(profile.get("device"))
    phone_only = bool(re.search(r"\b(phone|mobile|hp|termux|android)\b", device, re.I))
    constraints = ["No automatic invocation: host must dispatch or owner must relay.",
                   "No new spending, subscriptions, or resource provisioning without authorization.",
                   "Use supplied model labels only; host selects models and enforces policy.",
                   "Verify actual tool access and quota before dispatch."]
    if phone_only:
        constraints.append("Prefer existing remote execution; do not assume a desktop or local runtime.")
    if critical:
        constraints.append("Production or real-payment acceptance requires authorized evidence.")
    if independent_required and not reviewer_assigned:
        constraints.append("Independent reviewer unavailable; hold acceptance until separately verified.")
    if not independent_required:
        constraints.append("A routine task may use only a lead; the full release gate still requires distinct independent review.")
    if not candidates:
        constraints.append("No reported usable AI; owner must identify available execution access.")
    return {
        "stack": recommend_stack(profile, project),
        "strategy": "hold" if not candidates else "lead_and_review" if reviewer_assigned else "lead_only",
        "complexity": "high" if complex_project else "low",
        "assignments": assignments,
        "route": {"domain": target, "owner_role": "lead", "review_role": "independent_reviewer"
                  if independent_required else None},
        "resource_policy": {"budget": budget_state, "new_spend_authorized": spend_allowed,
                            "device": device, "plan": _label(profile.get("plan")),
                            "experience": _label(profile.get("experience")),
                            "automatic_invocation": False},
        "evidence_gate": {"status": "HOLD", "independent_required": independent_required,
                          "independent_assigned": reviewer_assigned,
                          "release_independent_required": True,
                          "release_independent_assigned": reviewer_assigned,
                          "requires": ["Exact artifact/version", "Observed acceptance checks",
                                       "Distinct reviewer identity and evidence" if independent_required
                                       else "Verified task outcome"]},
        "constraints": constraints,
    }
