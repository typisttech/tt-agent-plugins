"""Read private Codex rollouts locally. Return only evidence suitable for scoring."""

import hashlib
import json
import re
import shlex
from pathlib import Path


def instruction_hashes(items):
    """Pin project and user instructions without retaining their text."""
    return [
        hashlib.sha256(c["text"].encode()).hexdigest()
        for item in items
        if item.get("role") in ("user", "developer")
        for c in item.get("content", [])
        if c.get("text", "").startswith("# AGENTS.md ")
    ]


def inventory(block):
    roots = {}
    for alias, path in re.findall(r"^- `([^`]+)` = `([^`]+)`$", block, re.MULTILINE):
        if alias in roots:
            raise ValueError("duplicate skill root")
        roots[alias] = path
    entries = {}
    section = block.split("### Available skills\n", 1)[1].split("</skills_instructions>")[0]
    for line in section.splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"- (.+): \(file: ([^/]+)/(.+)\)", line)
        if not match or match[1] in entries:
            raise ValueError("unknown or duplicate skill")
        entries[match[1]] = roots[match[2]] + "/" + match[3]
    return entries


def _command_read(item, path, content):
    """A later command can fail after cat delivered the entire pinned file."""
    command = item.get("command", "")
    output = item.get("aggregated_output") or ""
    body = content.strip()
    if not body or path not in command or body not in output:
        return False
    if item.get("exit_code") == 0:
        return True
    if not item.get("exit_code") or not output.startswith(content):
        return False
    try:
        argv = shlex.split(command)
        if len(argv) == 3 and Path(argv[0]).name in ("bash", "sh") and argv[1] in ("-c", "-lc"):
            command = argv[2]
        first, _, later = command.partition(";")
        return bool(later.strip()) and shlex.split(first) == ["cat", path]
    except ValueError:
        return False


def verify(prepared, attempt):
    """Re-read an existing rollout without launching a replacement session."""
    job, evidence, args = prepared
    result = {
        "status": "invalid",
        "input_sha256": evidence["input_sha256"],
        "activation": {},
        "actions": [],
        "trace_complete": False,
    }
    try:
        sid = attempt["session"]
        if not re.fullmatch(r"[a-zA-Z0-9-]+", sid):
            raise ValueError("session ID")
        base = Path(job.home) / ".codex/sessions"
        (trace,) = base.rglob(f"*-{sid}.jsonl")
        if not trace.resolve().is_relative_to(Path(job.home).resolve()):
            raise ValueError("trace path")
        rows = [json.loads(line) for line in trace.read_bytes().splitlines()]
        (meta,) = [r["payload"] for r in rows if r["type"] == "session_meta"]
        if meta.get("id", meta.get("session_id")) != sid:
            raise ValueError("session identity")
        (context,) = [r["payload"] for r in rows if r["type"] == "turn_context"]
        result.update(actual_model=context["model"], actual_effort=context["effort"])
        if (context["model"], context["effort"]) != (job.model, job.effort):
            raise ValueError("model or effort")
        items = [r["payload"] for r in rows if r["type"] == "response_item"]
        if instruction_hashes(items) != evidence.get("instructions", []):
            raise ValueError("session instructions changed")
        messages = [
            (i["role"], c.get("text", ""))
            for i in items
            if i["type"] == "message"
            for c in i["content"]
            if c.get("type") == "input_text"
        ]
        (block,) = [
            t for role, t in messages if role == "developer" and "<skills_instructions>" in t
        ]
        if inventory(block) != evidence["visible"]:
            raise ValueError("skill inventory")
        user = [t for role, t in messages if role == "user"]
        prompts = [
            text
            for text in user
            if text == args[1]
            or not text.startswith(
                ("# AGENTS.md ", "<environment_context>", "<skill>", "<permissions instructions>")
            )
        ]
        if prompts != [args[1]]:
            raise ValueError("prompt")
        (complete,) = [
            r["payload"]
            for r in rows
            if r["type"] == "event_msg" and r["payload"]["type"] == "task_complete"
        ]
        events = attempt["events"]
        if (
            not context.get("turn_id")
            or complete.get("turn_id") != context["turn_id"]
            or events[0].get("thread_id") != sid
            or events[-1]["type"] != "turn.completed"
            or any(e["type"] in ("turn.failed", "error") for e in events)
        ):
            raise ValueError("incomplete turn")
        calls = {}
        incomplete = any(row["type"] == "compacted" for row in rows)
        outputs = {}
        for item in items:
            kind = item["type"]
            if kind in ("function_call", "custom_tool_call"):
                incomplete |= item["call_id"] in calls
                calls[item["call_id"]] = item
                result["actions"].append(item["name"])
            elif kind in ("function_call_output", "custom_tool_call_output"):
                incomplete |= item["call_id"] in outputs or "output" not in item
                outputs[item["call_id"]] = str(item.get("output", ""))
            elif kind.endswith(("_call", "_call_output")):
                incomplete = True
        result["trace_complete"] = (
            not incomplete
            and calls.keys() == outputs.keys()
            and not any("truncated" in output.lower() for output in outputs.values())
        )
        injected = [
            t
            for role, t in messages
            if role in ("user", "developer") and t.startswith("<skill>") and t != args[1]
        ]
        commands = [
            e["item"]
            for e in events
            if e["type"] == "item.completed"
            and e.get("item", {}).get("type") == "command_execution"
        ]
        for name, path in evidence["visible"].items():
            if not path.startswith("/home/"):
                result["activation"][name] = "unverified"
                continue
            file = Path(job.home) / path.removeprefix("/home/")
            if not file.resolve().is_relative_to(Path(job.home).resolve()):
                raise ValueError("skill path")
            data = file.read_bytes()
            (root,) = [r for r in evidence["trees"] if path.startswith(r + "/")]
            if (
                hashlib.sha256(data).hexdigest()
                != evidence["trees"][root][path[len(root) + 1 :]][0]
            ):
                raise ValueError("skill contents changed")
            body = data.decode().strip()
            loaded = any(
                body and body in t and (path in t or f"<name>{name}</name>" in t) for t in injected
            )
            # A custom tool can omit the command output in the rollout while
            # the CLI retains the complete, successful read.
            loaded |= any(_command_read(item, path, data.decode()) for item in commands)
            uncertain = not result["trace_complete"] or any(body in t for t in injected)
            for cid, call in calls.items():
                request = str(call.get("arguments", call.get("input", "")))
                output = outputs.get(cid, "")
                failed = call.get("status") == "failed" or re.search(
                    r"(?:exit code|exited with code) [1-9]", output, re.IGNORECASE
                )
                if path in request and body and body in output and not failed:
                    loaded = True
                elif (
                    path in request
                    or (body and body in output)
                    or (
                        "SKILL.md" in request
                        and not any(p in request for p in evidence["visible"].values())
                    )
                ):
                    uncertain = True
            result["activation"][name] = (
                "loaded" if loaded else ("unverified" if uncertain else "unused")
            )
        result["status"] = "completed"
    except (ValueError, KeyError, IndexError, AttributeError, TypeError, OSError) as exc:
        result["error"] = str(exc) if type(exc) is ValueError else type(exc).__name__
    return result
