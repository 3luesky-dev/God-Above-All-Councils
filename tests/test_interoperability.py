"""Contract regression: the same supplied context is usable in all local helpers."""
import unittest

from council.onboarding import next_question, readiness
from council.routing import recommend
from council.workflow import required_stages


class TestSharedVocabulary(unittest.TestCase):
    def test_structured_expert_profile(self):
        profile = {"ai": ["A", "B"], "model": {"A": "fixture-a", "B": "fixture-b"},
                   "device": "phone", "plan": "fixture", "budget": 0, "quota": {"A": 5, "B": 3},
                   "experience": "expert"}
        project = {"goal": "Local synthetic authorization demo", "kind": "website",
                   "existing": {"language": "Python"}, "deployment": "local", "dependencies": []}
        self.assertIsNone(next_question(profile, project))
        self.assertTrue(readiness(profile, project)["ready"])
        self.assertIn("ux", required_stages(project))
        self.assertEqual(recommend(profile, project)["strategy"], "lead_and_review")

    def test_unknown_agent_not_invented(self):
        self.assertEqual(recommend({"ai": "unknown"}, {"kind": "documentation"})["strategy"], "hold")
        self.assertEqual(recommend({"ai": ["", "skip"]}, {"kind": "software"})["strategy"], "hold")

    def test_tool_alias_and_existing_description(self):
        self.assertIn("automated_verification",
                      required_stages({"kind": "tool", "existing": "Prior example project"}))
        self.assertEqual(next_question(
            {"ai": "A", "model": "fixture", "device": "phone", "plan": "fixture",
             "budget": 0, "quota": 1, "experience": "beginner"},
            {"goal": "Build demo", "kind": "not a meaningful kind"})["key"], "kind")

    def test_explicit_absence_does_not_force_existing_stack(self):
        report = recommend({"ai": "A"}, {"goal": "A static web page", "kind": "website", "existing": "none"})
        self.assertEqual(report["stack"]["candidates"][0]["name"], "Static web")


if __name__ == "__main__":
    unittest.main()
