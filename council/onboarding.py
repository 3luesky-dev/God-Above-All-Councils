"""Adaptive one-question intake for Council's offline alpha.

Input is local, user-supplied context. No provider queries, estimates, or
automatic execution authority. "unknown" and "skip" are explicit answers;
readiness surfaces unresolved facts rather than reasking indefinitely.
"""
from math import isfinite

from .schema import normalize_kind

_QUESTIONS = (
    ("project", "goal", "What outcome do you want, in one or two sentences?",
     "Name the outcome, not an implementation yet."),
    ("profile", "ai", "Which AI or coding assistant do you have access to?",
     "Use an assistant you already have before adding another."),
    ("profile", "model", "Which model can you use now?",
     "Use its exact name if known; unknown is fine."),
    ("profile", "device", "Which device and environment can you actually use?",
     "Choose a workflow supported by your available device."),
    ("profile", "plan", "Is your AI plan free, paid, or unknown?",
     "Do not assume paid capabilities or access from a model name."),
    ("profile", "budget", "What spending limit applies (amount and currency, or zero)?",
     "Use zero if you want a no-new-spending workflow."),
    ("profile", "quota", "What current usage limit or remaining allowance is known?",
     "Use your account's actual limit if visible; otherwise say unknown."),
    ("profile", "experience", "How comfortable are you with coding and operating tools?",
     "Describe what you can do without assistance."),
    ("project", "kind", "What kind of project is this?",
     "Choose software, web, app, service, library, CLI, documentation, research, or other."),
    ("project", "existing", "Is there an existing project or repository to preserve?",
     "Reuse it if authorized and accessible; otherwise start isolated."),
    ("project", "deployment", "Where must the result run or be delivered?",
     "Use local or isolated verification first when possible."),
    ("project", "dependencies", "Which external dependencies, access needs, or blockers are material?",
     "An empty list or none means no known external dependency."),
)

_UNKNOWN = {"unknown", "skip", "not sure", "unsure", "tidak tahu", "belum tahu", "lewati"}
_AMBIGUOUS = {"", "?", "n/a"}
# Experience is not an execution dependency: an unclear skill level calls for
# beginner-safe guidance, not blocking a plan. Everything else needs explicit
# resolution before this conservative readiness gate passes.
_MATERIAL = {(t, k) for t, k, _, _ in _QUESTIONS if k != "experience"}


def _status(target, key, values):
    val = values.get(key)
    if isinstance(val, str):
        text = val.strip().casefold()
        if text in _UNKNOWN:
            return "unknown"
        if text in _AMBIGUOUS:
            return "missing"
        if key == "kind" and normalize_kind(text) is None:
            return "missing"
        return "known"
    if key == "ai" and isinstance(val, list) and val:
        statuses = []
        for candidate in val:
            label = candidate.get("name") if isinstance(candidate, dict) else candidate
            statuses.append(_status(target, key, {key: label}))
        return "missing" if "missing" in statuses else "unknown" if "unknown" in statuses else "known"
    if key in {"model", "quota"} and isinstance(val, dict) and val:
        if key == "quota" and set(val) == {"remaining"}:
            return _status(target, key, {key: val["remaining"]})
        if any(not isinstance(name, str) or not name.strip() for name in val):
            return "missing"
        statuses = [_status(target, key, {key: item}) for item in val.values()]
        return "missing" if "missing" in statuses else "unknown" if "unknown" in statuses else "known"
    if key == "existing" and isinstance(val, dict) and val:
        return "known"
    if key in {"budget", "quota"} and type(val) in (int, float):
        if type(val) is float and not isfinite(val):
            return "missing"
        return "known" if val >= 0 else "missing"
    if key == "existing" and type(val) is bool:
        return "known"
    if key == "dependencies" and isinstance(val, list):
        if all(isinstance(item, str) and item.strip() for item in val):
            if any(item.strip().casefold() in _UNKNOWN for item in val):
                return "unknown"
            return "known"
    return "missing"


def _contexts(profile, project):
    if not isinstance(profile, dict) or not isinstance(project, dict):
        raise TypeError("profile and project must be dictionaries")
    return {"profile": profile, "project": project}


def next_question(profile: dict, project: dict) -> dict | None:
    """Return only the next missing item. Known facts and explicit skips stay answered."""
    data = _contexts(profile, project)
    for target, key, question, advice in _QUESTIONS:
        if _status(target, key, data[target]) != "missing":
            continue
        if key == "deployment":
            device = profile.get("device")
            if isinstance(device, str) and device.strip().casefold() in {
                "phone", "mobile", "android", "iphone", "hp", "smartphone"
            }:
                advice = "Prefer a phone-accessible workflow; verify remote execution access before depending on it."
        if key == "kind" and profile.get("budget") == 0:
            advice = "Prefer a small local or isolated prototype with no new spending."
        return {"key": key, "target": target, "question": question,
                "recommendation": advice}
    return None


def readiness(profile: dict, project: dict) -> dict:
    """Return explicit fact coverage and conservative readiness, not permission to act.

    Qualified keys prevent ambiguity. complete means intake has no missing
    answers; ready means intake is complete and no material answer is unknown.
    A caller must separately verify permissions, technical claims and budget.
    """
    data = _contexts(profile, project)
    answered, missing, blockers = [], [], []
    for target, key, _, _ in _QUESTIONS:
        name = f"{target}.{key}"
        state = _status(target, key, data[target])
        if state == "missing":
            missing.append(name)
            continue
        answered.append(name)
        if state == "unknown" and (target, key) in _MATERIAL:
            blockers.append(name)
    return {"answered": answered, "missing": missing, "blockers": blockers,
            "complete": not missing, "ready": not missing and not blockers}
