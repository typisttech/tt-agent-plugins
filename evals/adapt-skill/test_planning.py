"""Check planning fixtures and preflight without launching a model."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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

    def test_frozen_inputs_are_data_only(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            run = root / "run"
            empty = root / "empty"
            empty.mkdir()
            control = b.preflight(
                b.sandbox(empty, home=root / "control"), "hello", [root]
            )
            for key in planning.TASKS:
                with self.subTest(key=key):
                    case = planning.freeze_case(b, run, key, "manual reviewer")
                    job = b.Job(key, "mock", "low", root / key, root / (key + "-home"))
                    (prepared,) = b.prepare(run, {key: case}, [job], control, [root])
                    self.assertNotIn(planning.SKILL, prepared[2][1])
                    evidence = prepared[1]
                    self.assertEqual(evidence["visible"], control["visible"])
                    self.assertEqual(
                        set(evidence["skill_inputs"]),
                        set(planning.fixture(key)["skill_inputs"]),
                    )
                    upstream = job.work / "bulletin/SKILL.md"
                    self.assertEqual(upstream.exists(), key != "missing-entry")
                    self.assertEqual(
                        (job.work / "offline").exists(), key != "replay-plan"
                    )
                    if key != "replay-plan":
                        self.assertIn("python3 offline/validate.py", case["prompt"])
                        b.run(
                            b.sandbox(job.work),
                            "python3",
                            "offline/validate.py",
                            "plugins/team/plugin.json",
                        )
                        catalog = json.loads(
                            (job.work / ".agents/plugins/marketplace.json").read_text()
                        )
                        package = job.work / catalog["plugins"][0]["source"]["path"]
                        self.assertEqual(
                            json.loads((package / "plugin.json").read_text())["name"],
                            "team",
                        )
                        self.assertTrue(
                            (package / "skills/bulletin/SKILL.md").is_file()
                        )
                    if key == "compare-plan":
                        upstream.write_text("changed")
                        with (
                            patch.object(b, "_launch") as launch,
                            self.assertRaisesRegex(ValueError, "preflight changed"),
                        ):
                            b.launch(prepared)
                        launch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
