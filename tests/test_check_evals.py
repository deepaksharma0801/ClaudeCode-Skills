"""Tests for scripts/check_evals.py: flag eval prompts that point at material they don't include."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check_evals", ROOT / "scripts" / "check_evals.py")
check_evals = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_evals)


def ev(prompt, **extra):
    return {"id": 1, "prompt": prompt, "expected_output": "x", "expectations": ["y"], **extra}


class CheckEvals(unittest.TestCase):
    def run_on(self, *evals):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "evals.json"
            path.write_text(json.dumps({"skill_name": "t", "evals": list(evals)}))
            old = check_evals.ROOT
            check_evals.ROOT = Path(d)
            try:
                return check_evals.check_file(path)
            finally:
                check_evals.ROOT = old

    def test_flags_pointer_without_material(self):
        _, flagged = self.run_on(ev("Review this Deployment YAML for production."))
        self.assertEqual(len(flagged), 1)
        self.assertIn("this Deployment YAML", flagged[0][1])

    def test_fenced_block_counts_as_material(self):
        _, flagged = self.run_on(ev("Review this Deployment YAML.\n\n```yaml\nkind: Deployment\n```"))
        self.assertEqual(flagged, [])

    def test_pasted_lines_count_as_material(self):
        _, flagged = self.run_on(ev("Here are my notes:\n- a\n- b\n- c"))
        self.assertEqual(flagged, [])

    def test_inline_quote_counts_as_material(self):
        _, flagged = self.run_on(ev("Make this review comment kinder: 'This is wrong. Did you even test it??'"))
        self.assertEqual(flagged, [])

    def test_apostrophes_are_not_a_quote(self):
        _, flagged = self.run_on(ev("This Cypress test fails because the button isn't clickable yet. I'll add a wait."))
        self.assertEqual(len(flagged), 1)

    def test_possessive_without_pointer_is_not_flagged(self):
        _, flagged = self.run_on(ev("Write a PRD for adding team workspaces to our note-taking app."))
        self.assertEqual(flagged, [])

    def test_time_phrases_are_not_pointers(self):
        _, flagged = self.run_on(ev("Summarize what shipped this week for the team."))
        self.assertEqual(flagged, [])

    def test_opt_out_and_files(self):
        _, a = self.run_on(ev("Here's a 200MB log from the outage. What happened?", no_material_ok=True))
        _, b = self.run_on(ev("Profile this file.", files=["evals/files/data.csv"]))
        self.assertEqual((a, b), ([], []))

    def test_basic_schema_problems(self):
        problems, _ = self.run_on(ev("Ok."), {"id": 1, "prompt": "", "expected_output": ""})
        text = "\n".join(problems)
        self.assertIn("duplicate id", text)
        self.assertIn("empty prompt", text)


if __name__ == "__main__":
    unittest.main()
