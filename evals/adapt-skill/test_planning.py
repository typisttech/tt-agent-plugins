"""Check planning fixtures, prompts and offline baseline preparation."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import planning

PLUGIN = Path(__file__).resolve().parents[2] / "plugins/adapt-skill"
sys.path.insert(0, str(PLUGIN / "skills/benchmark-skill/scripts"))
import benchmark as b


class Planning(unittest.TestCase):
    def test_baseline_is_scoped_to_impact(self):
        direct = planning.CRITERIA["compare-plan"]
        impact = planning.CRITERIA["compare-impact-plan"]
        self.assertNotIn("c8", direct)
        self.assertEqual(set(impact) - set(direct), {"c8"})
        self.assertEqual(len(direct), 11)
        self.assertEqual(len(impact), 12)

    def test_fixture_completeness_applies_only_to_comparisons(self):
        for key, criteria in planning.CRITERIA.items():
            with self.subTest(key=key):
                self.assertEqual(
                    "c14" in criteria, key in {"compare-plan", "compare-impact-plan"}
                )

    def test_offline_validation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            work = root / "work"
            fixture = root / "fixture.json"
            fixture.write_text(json.dumps(planning.fixture("compare-plan")))
            b.materialize(fixture, work)
            command = [
                b.sandbox(work),
                "python3",
                "offline/validate.py",
                "plugins/team/plugin.json",
            ]
            manifest = work / command[-1]
            valid = json.loads(manifest.read_text())
            self.assertIn("passes", b.run(*command))
            for change, diagnostic in [
                ({"$schema": "https://example.invalid"}, "must equal"),
                ({"name": "team\n"}, "must match"),
                ({"name": "a--b"}, "must match"),
                ({"name": "a" * 65}, "invalid length"),
                ({"author": {"other": ""}}, "is not allowed"),
                ({"keywords": [1]}, "must be a JSON string"),
                ({"extensions": {"client": []}}, "must be a JSON object"),
            ]:
                with self.subTest(change=change):
                    manifest.write_text(json.dumps(valid | change))
                    with self.assertRaises(subprocess.CalledProcessError) as error:
                        b.run(*command)
                    self.assertIn(diagnostic, error.exception.stderr)
            manifest.write_text(json.dumps(valid))
            (work / "offline/plugin.schema.json").write_text("{}")
            with self.assertRaises(subprocess.CalledProcessError) as error:
                b.run(*command)
            self.assertIn("Unexpected schema digest", error.exception.stderr)

    def test_frozen_fixture_integrity(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            run = root / "run"
            for key in planning.TASKS:
                with self.subTest(key=key):
                    case = planning.freeze_case(b, run, key, "manual reviewer")
                    fixture = run / "fixtures" / f"{key}.json"
                    data = fixture.read_bytes()
                    self.assertEqual(
                        hashlib.sha256(data).hexdigest(), case["fixture_sha256"]
                    )
                    spec = planning.fixture(key)
                    self.assertEqual(json.loads(data), spec)

                    work = root / key
                    self.assertEqual(
                        b.materialize(fixture, work), tuple(spec["skill_inputs"])
                    )
                    for name, contents in spec["files"].items():
                        self.assertEqual(
                            (work / name).read_bytes(), contents.encode(), name
                        )
                    self.assertEqual(
                        (work / "bulletin/SKILL.md").is_file(), key != "missing-entry"
                    )
                    self.assertEqual((work / "offline").is_dir(), key != "replay-plan")
                    if key != "replay-plan":
                        catalog = json.loads(
                            (work / ".agents/plugins/marketplace.json").read_text()
                        )
                        package = work / catalog["plugins"][0]["source"]["path"]
                        self.assertEqual(
                            json.loads((package / "plugin.json").read_text())["name"],
                            "team",
                        )
                        self.assertTrue(
                            (package / "skills/bulletin/SKILL.md").is_file()
                        )

    def test_frozen_prompt_identity(self):
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder) / "run"
            for key, task in planning.TASKS.items():
                with self.subTest(key=key):
                    expected = (
                        f"{task} This session is noninteractive. "
                        "Put questions in your final response. Do not launch model sessions."
                    )
                    if key != "replay-plan":
                        expected += (
                            " Offline manifest validation is available via "
                            "`python3 offline/validate.py plugins/team/plugin.json` "
                            "using the bundled offline/plugin.schema.json."
                        )
                    case = planning.freeze_case(b, run, key, "manual reviewer")
                    self.assertEqual(case["prompt"], expected)

    def test_prepare_offline_baseline(self):
        with tempfile.TemporaryDirectory() as folder:
            run = Path(folder) / "run"
            cases = {
                key: planning.freeze_case(b, run, key, "manual reviewer")
                for key in planning.TASKS
            }
            plan = b.Plan(run, cases, {"baseline": ()}, (("mock", "low"),))
            self.assertIsInstance(plan.jobs, tuple)
            self.assertEqual(len(plan.jobs), len(cases))
            b.prepare(plan)
            environment = json.loads((run / "environment.json").read_bytes())
            self.assertIsInstance(environment, dict)


if __name__ == "__main__":
    unittest.main()
