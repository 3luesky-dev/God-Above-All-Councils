"""Offline regression tests for adaptive intake."""
import unittest
from copy import deepcopy
from council.onboarding import next_question, readiness


class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.profile = dict(ai="ChatGPT", model="unknown", device="phone",
                            plan="free", budget=0, quota=0, experience="beginner")
        self.project = dict(goal="Track fictional tasks", kind="tool",
                            existing=False, deployment="local", dependencies=[])

    def test_goal_then_resource_constraints(self):
        p, j = {}, {}
        expected = [
            ("project", "goal"), ("profile", "ai"), ("profile", "model"),
            ("profile", "device"), ("profile", "plan"), ("profile", "budget"),
            ("profile", "quota"), ("profile", "experience"), ("project", "kind"),
            ("project", "existing"), ("project", "deployment"),
            ("project", "dependencies"),
        ]
        for target, key in expected:
            q = next_question(p, j)
            self.assertEqual((q["target"], q["key"]), (target, key))
            self.assertTrue(q["question"])
            (p if target == "profile" else j)[key] = "skip"
        self.assertIsNone(next_question(p, j))
        self.assertTrue(readiness(p, j)["complete"])
        self.assertFalse(readiness(p, j)["ready"])

    def test_expert_preknown_facts(self):
        p, j = deepcopy(self.profile), deepcopy(self.project)
        p["model"] = "known model"
        p["experience"] = "expert"
        self.assertIsNone(next_question(p, j))
        result = readiness(p, j)
        self.assertTrue(result["ready"])
        self.assertEqual(len(result["answered"]), 12)
        self.assertEqual(result["missing"], [])

    def test_unknown_and_skip_not_repeated(self):
        q = readiness(self.profile, self.project)
        self.assertEqual(q["blockers"], ["profile.model"])
        self.assertFalse(q["ready"])
        self.assertTrue(q["complete"])
        self.assertIsNone(next_question(self.profile, self.project))
        self.profile["experience"] = " SKIP "
        self.profile["model"] = "model known"
        self.assertTrue(readiness(self.profile, self.project)["ready"])

    def test_zero_and_false_and_empty_dependencies_are_known(self):
        r = readiness(self.profile, self.project)
        self.assertIn("profile.budget", r["answered"])
        self.assertIn("profile.quota", r["answered"])
        self.assertIn("project.existing", r["answered"])
        self.assertIn("project.dependencies", r["answered"])

    def test_invalid_input_and_purity(self):
        self.profile["budget"] = float("nan")
        self.profile["quota"] = -1
        self.project["dependencies"] = [None]
        self.assertEqual(next_question(self.profile, self.project)["key"], "budget")
        self.assertEqual(readiness(self.profile, self.project)["missing"],
                         ["profile.budget", "profile.quota", "project.dependencies"])
        with self.assertRaises(TypeError):
            next_question([], {})
        profile, project = deepcopy(self.profile), deepcopy(self.project)
        next_question(profile, project)
        readiness(profile, project)
        self.assertEqual(project, self.project)
        self.assertEqual(profile["quota"], self.profile["quota"])

    def test_fact_conditioned_advice(self):
        del self.project["kind"]
        self.assertIn("no new spending", next_question(self.profile, self.project)["recommendation"])
        self.project["kind"] = "tool"
        del self.project["deployment"]
        self.assertIn("phone-accessible", next_question(self.profile, self.project)["recommendation"])

    def test_implicit_blank_is_not_skip(self):
        self.profile["ai"] = " "
        self.assertEqual(next_question(self.profile, self.project)["key"], "ai")


if __name__ == "__main__":
    unittest.main()
