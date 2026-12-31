"""Check published pruning limits against the driver exercised by test_driver."""

import re
import sys
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2] / "plugins/adapt-skill"
sys.path.insert(0, str(PLUGIN / "skills/benchmark-skill/scripts"))
from benchmark_driver import MINIMUM


class PruningPolicy(unittest.TestCase):
    def test_published_minimums(self):
        # The skill lists risk first. The reader guide lists the number first.
        for path in PLUGIN.rglob("*.md"):
            text = path.read_text().lower()
            limits = re.findall(r"^- (routine|subtle|high-risk) [^\n]*? (\d+) minimum", text, re.M)
            limits += [(risk, n) for n, risk in re.findall(r"(\d+) for (routine|subtle|high-risk)\b", text)]
            with self.subTest(path=path):
                for risk, n in limits:
                    self.assertEqual(int(n), MINIMUM[risk.removesuffix("-risk")], risk)
                if path in (PLUGIN / "README.md", PLUGIN / "skills/prune-skill/SKILL.md"):
                    self.assertEqual({risk.removesuffix("-risk") for risk, _ in limits}, set(MINIMUM))

    def test_routine_example_covers_both_configurations(self):
        design = (PLUGIN / "docs/benchmark-design.md").read_text()
        count = MINIMUM["routine"]
        row = next(line for line in design.splitlines() if "| Eligible to prune |" in line)
        self.assertEqual(re.findall(r"(\d+)/(\d+) pass", row), [(str(count), str(count))] * 2)

    def test_high_risk_approval(self):
        policy = (PLUGIN / "skills/prune-skill/SKILL.md").read_text()
        self.assertRegex(policy, r"(?i)high-risk[^\n]*\.\s+require explicit user approval by ID\b")


if __name__ == "__main__":
    unittest.main()
