"""Shared project-kind vocabulary for intake, routing and workflow."""
SOFTWARE_KINDS = {"software", "web", "app", "service", "library", "cli"}
KINDS = SOFTWARE_KINDS | {"documentation", "research", "other"}
_ALIASES = {
    "tool": "software", "website": "web", "application": "app",
    "bot": "service", "api": "service", "script": "cli",
    "docs": "documentation", "writing": "documentation",
    "design review": "other",
}


def normalize_kind(value):
    if not isinstance(value, str):
        return None
    kind = value.strip().casefold()
    kind = _ALIASES.get(kind, kind)
    return kind if kind in KINDS else None
