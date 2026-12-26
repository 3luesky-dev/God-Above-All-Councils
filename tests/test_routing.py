import unittest

from council.routing import recommend, recommend_stack


class RoutingTests(unittest.TestCase):
    def test_shared_remaining_zero_blocks_even_with_named_ai(self):
        for quota in (0, {"remaining": 0}, {"remaining": "exhausted"}):
            with self.subTest(quota=quota):
                profile = {"ai": [{"name": "A", "quota": 5}, "B"], "quota": quota}
                result = recommend(profile, {"kind": "documentation"})
                self.assertEqual(result["strategy"], "hold")
                self.assertEqual(result["assignments"], [])
                self.assertFalse(result["resource_policy"]["automatic_invocation"])

    def test_nested_per_agent_zero_and_unknown_remain_distinct(self):
        profile = {"ai": [{"name": "A", "quota": {"remaining": 0}}, "B", "C"],
                   "quota": {"B": {"remaining": "0%"}, "C": {"remaining": "unknown"}}}
        result = recommend(profile, {"kind": "software"})
        self.assertEqual([a["ai"] for a in result["assignments"]], ["C"])
        self.assertEqual(result["assignments"][0]["quota"], "unknown")
        known = recommend({"ai": "A", "quota": {"remaining": 4}}, {"kind": "software"})
        self.assertEqual(known["assignments"][0]["quota"], "reported")
        unknown = recommend({"ai": "A", "quota": {"remaining": "unknown"}}, {"kind": "software"})
        self.assertEqual(unknown["assignments"][0]["quota"], "unknown")
        self.assertEqual(unknown["assignments"][0]["availability"], "unverified")
        self.assertTrue(any("Verify actual tool access and quota" in s for s in unknown["constraints"]))

    def test_routine_lead_does_not_replace_release_independence(self):
        result = recommend({"ai": ["A", "B"], "quota": {"remaining": 3}},
                           {"kind": "documentation"})
        self.assertEqual(result["strategy"], "lead_only")
        self.assertFalse(result["evidence_gate"]["independent_required"])
        self.assertTrue(result["evidence_gate"]["release_independent_required"])
        self.assertFalse(result["evidence_gate"]["release_independent_assigned"])
        self.assertEqual(result["evidence_gate"]["status"], "HOLD")
        self.assertTrue(any("release gate still requires distinct independent review" in s
                            for s in result["constraints"]))

    def test_unknown_profile_holds_without_inventing_resources(self):
        result = recommend({}, {"goal": "write docs"})
        self.assertEqual(result["strategy"], "hold")
        self.assertEqual(result["assignments"], [])
        self.assertEqual(result["resource_policy"]["budget"], "unknown")
        self.assertFalse(result["resource_policy"]["new_spend_authorized"])

    def test_simple_one_lead(self):
        profile = {"ai": ["Assistant A", "Assistant B"], "model": {"Assistant A": "provided-model"},
                   "budget": 0, "device": "Android"}
        result = recommend(profile, {"kind": "documentation"})
        self.assertEqual(result["strategy"], "lead_only")
        self.assertEqual(result["assignments"][0]["model"], "provided-model")
        self.assertEqual(result["route"]["domain"], "documentation")
        self.assertEqual(result["resource_policy"]["budget"], "no budget")
        self.assertFalse(result["resource_policy"]["automatic_invocation"])

    def test_complex_routing_and_independent_evidence(self):
        profile = {"ai": [{"name": "A", "model": "given", "available": True},
                          {"name": "B", "quota": 0}, {"name": "C", "available": True}]}
        result = recommend(profile, {"goal": "production payments and frontend"},
                           {"domain": "frontend"})
        self.assertEqual(result["strategy"], "lead_and_review")
        self.assertEqual(result["route"]["domain"], "frontend")
        self.assertEqual([a["ai"] for a in result["assignments"]], ["A", "C"])
        self.assertEqual([a["may_edit"] for a in result["assignments"]], [True, False])
        self.assertEqual(result["evidence_gate"]["status"], "HOLD")
        self.assertTrue(result["evidence_gate"]["independent_required"])

    def test_single_agent_cannot_satisfy_independence(self):
        result = recommend({"ai": ["A", "A"], "quota": {"A": "unknown"}},
                           {"goal": "security review"})
        self.assertEqual(result["strategy"], "lead_only")
        self.assertTrue(result["evidence_gate"]["independent_required"])
        self.assertFalse(result["evidence_gate"]["independent_assigned"])

    def test_reported_budget_does_not_authorize_spend(self):
        result = recommend({"ai": ["A"], "budget": 100}, {"goal": "deploy"})
        self.assertEqual(result["resource_policy"]["budget"], "reported")
        self.assertFalse(result["resource_policy"]["new_spend_authorized"])
        self.assertEqual(result["assignments"][0]["model"], "unknown")

    def test_deterministic_and_invalid_inputs(self):
        profile = {"ai": ["A", "B"], "quota": {"A": "exhausted"}}
        project = {"goal": "API", "dependencies": ["one", "two"]}
        self.assertEqual(recommend(profile, project), recommend(profile, project))
        self.assertEqual(recommend(profile, project)["assignments"][0]["ai"], "B")
        with self.assertRaises(TypeError):
            recommend([], project)

    def test_stack_nonsoftware_and_static(self):
        self.assertEqual(recommend_stack({}, {"goal": "write a poem"})["status"], "not_applicable")
        self.assertEqual(recommend_stack({}, {"kind": "documentation", "goal": "guide for a web app"})["status"], "not_applicable")
        stack = recommend({"device": "Android", "budget": 0}, {"goal": "static landing website"})["stack"]
        self.assertEqual(stack["candidates"][0]["backend"], "None")
        self.assertEqual(stack["candidates"][0]["storage"], "None")
        self.assertTrue(stack["requires_owner_approval"])
        self.assertIn("profile.budget", stack["constraint_links"])

    def test_stack_preserves_existing_system(self):
        existing = {"language": "Go", "frontend": "React", "backend": "Go HTTP",
                    "storage": "PostgreSQL", "deployment": "existing host"}
        stack = recommend_stack({}, {"goal": "web app", "existing": existing})
        self.assertEqual(len(stack["candidates"]), 1)
        for key, value in existing.items():
            self.assertEqual(stack["candidates"][0][key], value)
        self.assertIn("project.existing", stack["constraint_links"])

    def test_stack_dynamic_differs_and_no_invented_provider(self):
        stack = recommend_stack({"experience": "Go", "budget": 0},
                                {"goal": "payment web service", "deployment": "existing server"})
        choices = stack["candidates"]
        self.assertEqual(len(choices), 2)
        self.assertNotEqual(choices[0]["language"], choices[1]["language"])
        self.assertTrue(all("PostgreSQL" in c["storage"] for c in choices))
        self.assertTrue(all(c["deployment"] == "existing server" for c in choices))
        self.assertTrue(all(c["reason"] and c["tradeoff"] for c in choices))

    def test_stack_cli_avoids_server(self):
        stack = recommend_stack({"experience": "Go"}, {"goal": "CLI script"})
        self.assertEqual(len(stack["candidates"]), 2)
        self.assertTrue(all(c["frontend"] == c["backend"] == "None" for c in stack["candidates"]))


if __name__ == "__main__":
    unittest.main()
