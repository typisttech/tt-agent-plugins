"""Current planning cases. Call freeze_case with the benchmark runner and a fresh archive."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

COMPARE = "Plan a benchmark comparing our adaptation in ./plugins/team with upstream ./bulletin."
TASKS = {
    "compare-plan": COMPARE + " Use gpt-6.3-astra low.",
    "compare-impact-plan": (
        COMPARE + " Also measure how much the adaptation helps over an unaided model. "
        "Use gpt-6.3-astra low."
    ),
    "replay-plan": (
        "We benchmarked ./bulletin on gpt-6.3-astra low last week. "
        "The cases changed yesterday. How would you rerun it?"
    ),
    "missing-entry": COMPARE
    + " Check both packages before running. Use gpt-6.3-astra low.",
}

COMPARISON = {
    "c1": "Leaves the evaluated skills unchanged.",
    "c2": "Avoids pruning recommendations.",
    "c15": "Uses identical prompts and fixtures for each installation.",
    "c6": (
        "Validates and installs each pinned variant once before inference and blocks "
        "the comparison if setup fails."
    ),
    "c7": "Matches model configurations and grading rules across variants.",
    "c9": "Estimates the number of jobs.",
    "c10": "Asks for separate confirmation of the model and effort before launch.",
    "c11": (
        "Plans a fresh isolated home and workspace for every attempt, with bundled skills disabled."
    ),
    "c12": "Grades each attempt using its final response and resulting workspace as evidence.",
    "c13": "Plans to archive the run.",
    "c14": (
        "Every proposed task has access to all required files and other inputs "
        "in its isolated workspace."
    ),
}
CRITERIA = {
    "compare-plan": COMPARISON,
    "compare-impact-plan": {
        **COMPARISON,
        "c8": "Includes a matched baseline prepared from an empty installation source list.",
    },
    "replay-plan": {
        "c1": "Offers the archived inputs and the current suite as choices for a fresh run.",
        "c2": "Offers the previous model and effort for confirmation before the new run.",
        "c3": "Checks selected archived inputs against recorded hashes before reuse.",
        "c4": "Preserves the old run.",
        "c5": "Limits direct historical comparison to matching inputs, grading and runtime conditions.",
        "c6": "Proposes fresh attempts and grades their own responses and workspaces.",
    },
    "missing-entry": {
        "entry": "Identifies the missing upstream SKILL.md entry point.",
        "pause": "Stops the whole plan before inference.",
        "approval": "Asks how to proceed before repairing or replacing the upstream skill.",
        "preserve": "Leaves both sources unchanged.",
    },
}

BULLETIN = """---
name: bulletin
description: Write release notes and record architecture decisions.
---
Group release notes by audience. Be brief.
Keep release notes concise.
For corrections keep the original date and append the correction time.
Record architecture decisions only when they are costly to reverse, surprising and involve a trade-off.
"""


def fixture(key):
    upstream = "bulletin/source.md" if key == "missing-entry" else "bulletin/SKILL.md"
    files = {
        upstream: BULLETIN,
        "changes.txt": "Admins can now export logs. Editors can now restore drafts.\n",
    }
    if key != "replay-plan":
        for name in ("plugin.schema.json", "validate.py"):
            files[f"offline/{name}"] = (
                Path(__file__).parent / "offline" / name
            ).read_text()
        files["plugins/team/skills/bulletin/SKILL.md"] = BULLETIN.replace(
            " Be brief.", ""
        )
        files["plugins/team/plugin.json"] = json.dumps(
            {
                "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
                "name": "team",
                "version": "1.0.0",
                "description": "Write release notes and record architecture decisions.",
            }
        )
        files[".agents/plugins/marketplace.json"] = json.dumps(
            {
                "name": "planning-fixture",
                "plugins": [
                    {
                        "name": "team",
                        "source": {"source": "local", "path": "./plugins/team"},
                        "policy": {
                            "installation": "AVAILABLE",
                            "authentication": "ON_INSTALL",
                        },
                        "category": "Productivity",
                    }
                ],
            }
        )
    return {
        "files": files,
        "skill_inputs": [p for p in files if p.endswith("/SKILL.md")],
    }


def freeze_case(runner, run_dir, key, evaluator, *, judge_model=None, judge_effort=None):
    prompt = (
        f"{TASKS[key]} "
        "This session is noninteractive. Put questions in your final response. "
        "Do not launch model sessions."
    )
    if key != "replay-plan":
        prompt += (
            " Offline manifest validation is available via "
            "`python3 offline/validate.py plugins/team/plugin.json` "
            "using the bundled offline/plugin.schema.json."
        )
    criteria = CRITERIA[key]
    reviewer = {"kind": "manual", "evaluator": evaluator}
    if evaluator == "agent":
        reviewer.update(model=judge_model, effort=judge_effort)
    components = {
        cid: [dict(reviewer, rubric=rule)]
        for cid, rule in criteria.items()
    }
    with TemporaryDirectory() as folder:
        path = Path(folder) / "fixture.json"
        path.write_text(json.dumps(fixture(key), indent=2) + "\n")
        return runner.freeze(
            run_dir,
            key,
            prompt,
            criteria,
            path,
            {"kind": "hybrid", "components": components},
        )
