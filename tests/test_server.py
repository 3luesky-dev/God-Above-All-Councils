"""End-to-end local MCP stdio transport tests using the actual engine."""
import asyncio
import importlib.util
import json
from pathlib import Path
import sys
import unittest

from council import onboarding, routing, workflow


class TestMcpIntegration(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec("mcp"), "optional MCP SDK not installed")
    def test_stdio_actual_engine(self):
        asyncio.run(self._exercise())

    async def _exercise(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        profile = {
            "ai": ["Assistant A", "Assistant B"],
            "model": {"Assistant A": "fixture-a", "Assistant B": "fixture-b"},
            "device": "phone", "plan": "test fixture", "budget": 0,
            "quota": {"Assistant A": 10, "Assistant B": 5}, "experience": "beginner",
        }
        project = {
            "goal": "Build a local fictional credit top-up demo with authorization",
            "kind": "website", "existing": {"language": "Python", "storage": "SQLite"},
            "deployment": "local", "dependencies": [], "security": True,
            "version": 1, "commit": "a" * 40, "actor": "fixture-lead",
        }
        # Shared structured constraints are accepted across the three real modules.
        self.assertIsNone(onboarding.next_question(profile, project))
        self.assertTrue(onboarding.readiness(profile, project)["ready"])
        proposed = routing.recommend(profile, project)
        self.assertEqual(proposed["strategy"], "lead_and_review")
        self.assertFalse(proposed["resource_policy"]["new_spend_authorized"])
        stages = workflow.required_stages(project)
        self.assertIn("ux", stages)
        self.assertIn("security", stages)
        common = {"profile": profile, "project": project}
        finding = {"domain": "security", "title": "Check synthetic authorization"}
        calls = [
            ("next_question", {"profile": {}, "project": {}},
             onboarding.next_question({}, {})),
            ("readiness", common, onboarding.readiness(profile, project)),
            ("recommend", common, proposed),
            ("recommend", {**common, "finding": finding},
             routing.recommend(profile, project, finding)),
            ("required_stages", {"project": project}, stages),
            ("evaluate_gate", {"stage": "release_handoff", "evidence": {}, "project": project},
             workflow.evaluate_gate("release_handoff", {}, project)),
        ]
        params = StdioServerParameters(
            command=sys.executable,
            args=["-B", "-m", "council.server"],
            cwd=str(Path(__file__).resolve().parents[1]),
        )
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                initialized = await session.initialize()
                self.assertTrue(initialized.protocolVersion)
                listed = await session.list_tools()
                self.assertEqual(
                    {tool.name for tool in listed.tools},
                    {name for name, _, _ in calls},
                )
                for name, arguments, expected in calls:
                    with self.subTest(tool=name):
                        reply = await session.call_tool(name, arguments)
                        self.assertFalse(reply.isError, reply.content)
                        actual = reply.structuredContent
                        if actual is None:
                            values = [getattr(block, "text", "") for block in reply.content]
                            if isinstance(expected, list):
                                # SDK sometimes serializes an unstructured list as one
                                # text block per value.
                                if len(values) == 1:
                                    try:
                                        actual = json.loads(values[0])
                                    except json.JSONDecodeError:
                                        actual = values
                                else:
                                    actual = values
                            else:
                                actual = json.loads(values[0])
                        if isinstance(actual, dict) and set(actual) == {"result"} and actual != expected:
                            actual = actual["result"]
                        self.assertEqual(actual, expected)
                self.assertEqual(calls[-1][-1]["status"], "missing")


if __name__ == "__main__":
    unittest.main()
