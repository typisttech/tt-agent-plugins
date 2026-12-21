import json
import os
from pathlib import Path
import subprocess
import unittest


PLUGIN = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((PLUGIN / ".codex-plugin/plugin.json").read_text())
HOOKS = json.loads((PLUGIN / MANIFEST["hooks"]).read_text())
BASH_HOOK, = HOOKS["hooks"]["PreToolUse"]
HOOK, = BASH_HOOK["hooks"]
FIXTURES = json.loads(Path(__file__).with_name("commands.json").read_text())


def run_hook(shell, payload):
    result = subprocess.run(
        [shell, "-c", HOOK["command"]],
        input=payload,
        text=True,
        capture_output=True,
        check=True,
        env={**os.environ, "PLUGIN_ROOT": str(PLUGIN)},
    )
    if result.stderr:
        raise AssertionError(result.stderr)
    return result.stdout


def bash_event(command, **options):
    return json.dumps({
        "tool_name": BASH_HOOK["matcher"],
        "tool_input": {"command": command, **options},
    })


class HookTest(unittest.TestCase):
    def test_blocks_and_suggests_explicit_paths_under_dash(self):
        for command, paths in FIXTURES["block"].items():
            with self.subTest(command=command):
                output = json.loads(run_hook("dash", bash_event(command)))
                self.assertEqual(set(output), {"hookSpecificOutput"})
                decision = output["hookSpecificOutput"]
                self.assertEqual(set(decision), {
                    "hookEventName", "permissionDecision", "permissionDecisionReason",
                })
                self.assertEqual(decision["hookEventName"], "PreToolUse")
                self.assertEqual(decision["permissionDecision"], "deny")
                self.assertIn(paths, decision["permissionDecisionReason"])

    def test_ignores_other_commands_under_dash(self):
        for command in FIXTURES["allow"]:
            with self.subTest(command=command):
                self.assertEqual(run_hook("dash", bash_event(command)), "")

    def test_passes_brace_lists_when_hook_shell_expands_them(self):
        for command in FIXTURES["block"]:
            with self.subTest(command=command):
                self.assertEqual(run_hook("bash", bash_event(command)), "")

    def test_ignores_other_input(self):
        for payload in (
            "",
            "{",
            "null",
            "{}",
            bash_event(None),
            bash_event("cat dir/{a,b}.md", shell="/bin/bash"),
            json.dumps({"tool_name": "apply_patch", "tool_input": {"command": "cat dir/{a,b}.md"}}),
        ):
            with self.subTest(payload=payload):
                self.assertEqual(run_hook("dash", payload), "")


if __name__ == "__main__":
    unittest.main()
