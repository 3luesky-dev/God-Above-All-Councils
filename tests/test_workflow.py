import unittest

from council.workflow import evaluate_gate, required_stages


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.project = {"kind": "web", "version": 3, "commit": "a" * 40, "actor": "lead",
                        "existing": True, "runtime_required": True}
        kinds = {"requirements": "decision", "design": "design", "implementation": "artifact",
                 "automated_verification": "runtime_test", "independent_review": "review",
                 "ux": "ui_test", "ordinary_user": "first_use", "security": "security_review",
                 "documentation": "documentation", "git_hygiene": "git_check", "release_handoff": "handoff"}
        self.evidence = {key: {"version": 3, "commit": "a" * 40, "actor": "reviewer",
                               "kind": kind, "ref": f"receipt-{key}", "status": "pass"}
                         for key, kind in kinds.items()}
        self.evidence["implementation"]["actor"] = "lead"
        self.evidence["requirements"]["actor"] = "owner"

    def gate(self, stage="release_handoff"):
        return evaluate_gate(stage, self.evidence, self.project)

    def test_lifecycle_and_no_deploy_authority(self):
        report = self.gate()
        self.assertEqual(report["status"], "pass")
        self.assertIsNone(report["next"])
        self.assertEqual(report["role"], "owner")
        self.assertIn("owner release decision", report["reason"])

    def test_missing_prerequisite(self):
        del self.evidence["automated_verification"]
        report = self.gate()
        self.assertEqual((report["status"], report["next"], report["role"]),
                         ("missing", "automated_verification", "software_quality"))

    def test_stale_requirement_version_and_commit(self):
        for field, value in (("version", 2), ("commit", "b" * 40), ("commit", "aaaa")):
            with self.subTest(field=field, value=value):
                self.evidence["independent_review"][field] = value
                self.assertEqual(self.gate()["status"], "hold")
                self.evidence["independent_review"][field] = self.project[field]

    def test_self_approval_is_rejected(self):
        for stage in ("independent_review", "ux", "ordinary_user", "security"):
            with self.subTest(stage=stage):
                self.evidence[stage]["actor"] = "lead"
                self.assertEqual(self.gate()["next"], stage)
                self.assertEqual(self.gate()["status"], "hold")
                self.evidence[stage]["actor"] = "reviewer"

    def test_static_is_not_runtime(self):
        for kind in ("review", "static", "simulation", "automated_test"):
            self.evidence["automated_verification"]["kind"] = kind
            self.assertEqual(self.gate()["status"], "hold")

    def test_missing_reference_and_fail(self):
        self.evidence["security"]["ref"] = ""
        self.assertEqual(self.gate()["status"], "missing")
        self.evidence["security"]["ref"] = "receipt-security"
        self.evidence["security"]["status"] = "fail"
        self.assertEqual(self.gate()["status"], "hold")

    def test_unrelated_stage_skip(self):
        self.project["kind"] = "documentation"
        self.project["runtime_required"] = False
        for stage in ("design", "automated_verification", "ux", "ordinary_user", "security"):
            self.evidence.pop(stage)
            result = self.gate(stage)
            self.assertEqual(result["status"], "pass")
            self.assertIn(stage, result["skipped"])
        self.assertEqual(self.gate()["status"], "pass")

    def test_simple_vs_complex(self):
        simple = {"kind": "library", "existing": True}
        self.assertNotIn("design", required_stages(simple))
        self.assertIn("security", required_stages(simple))
        self.assertIn("automated_verification", required_stages(simple))
        self.assertNotIn("ux", required_stages(simple))
        self.assertIn("design", required_stages(dict(simple, complex=True)))

    def test_incomplete_project_metadata(self):
        self.project["commit"] = "aaa"
        self.assertEqual(self.gate()["status"], "missing")

    def test_mismatched_implementation_author(self):
        self.evidence["implementation"]["actor"] = "another"
        self.assertEqual(self.gate()["next"], "implementation")
        self.assertEqual(self.gate()["status"], "hold")

    def test_invalid_profile(self):
        self.project["ui"] = "false"
        self.assertEqual(self.gate()["status"], "hold")

    def test_unknown_stage(self):
        self.assertEqual(self.gate("deploy")["status"], "hold")


if __name__ == "__main__":
    unittest.main()
