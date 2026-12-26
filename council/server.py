"""Optional MCP stdio adapter. The calling host retains execution authority."""

from typing import Any

from . import onboarding, routing, workflow


def create_server():
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:
        raise RuntimeError(
            'MCP support requires the optional extra: python -m pip install ".[mcp]"'
        ) from exc

    server = FastMCP("God Above All Councils")

    @server.tool()
    def next_question(profile: dict, project: dict) -> Any:
        """Return the next missing onboarding question, if needed."""
        return onboarding.next_question(profile, project)

    @server.tool()
    def readiness(profile: dict, project: dict) -> Any:
        """Assess requirement readiness from supplied context."""
        return onboarding.readiness(profile, project)

    @server.tool()
    def recommend(profile: dict, project: dict, finding: dict | None = None) -> Any:
        """Recommend relevant review roles and routing; does not invoke agents."""
        return routing.recommend(profile, project, finding)

    @server.tool()
    def required_stages(project: dict) -> Any:
        """Return the applicable workflow stages."""
        return workflow.required_stages(project)

    @server.tool()
    def evaluate_gate(stage: str, evidence: dict, project: dict) -> Any:
        """Evaluate supplied evidence; a recommendation is not authorization."""
        return workflow.evaluate_gate(stage, evidence, project)

    return server


def main() -> None:
    create_server().run(transport="stdio")


if __name__ == "__main__":
    main()
