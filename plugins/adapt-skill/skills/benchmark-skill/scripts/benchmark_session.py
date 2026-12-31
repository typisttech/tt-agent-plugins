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
        match = re.fullmatch(r"- (\S+): (?:.+ )?\(file: ([^/\s]+)/(.+)\)", line)
        if not match or match[1] in entries or match[2] not in roots:
            raise ValueError("unknown or duplicate skill")
        entries[match[1]] = roots[match[2]] + "/" + match[3]
    return entries


def _shell_parts(command):
    """Split on unquoted operators before shlex removes quotes and escapes."""
    quote = None
    boundary = True
    start = i = 0
    while i < len(command):
        char = command[i]
        if char == "\\" and quote != "'":
            boundary = False
            i += 2
            continue
        if quote:
            if char == quote:
                quote = None
        elif char in "'\"":
            quote = char
        elif char == "#" and boundary:
            yield command[start:i], "\n"
            i = command.find("\n", i)
            if i == -1:
                return
            start = i + 1
            char = "\n"
        elif char in "();<>|&\n":
            operator = "&&" if command.startswith("&&", i) else char
            yield command[start:i], operator
            i += len(operator) - 1
            start = i + 1
        boundary = not quote and char in " \t\n();<>|&"
        i += 1
    yield command[start:], ""


def _shell_words(command):
    """Return the read arguments and whether a plain cat precedes another command."""
    commands = []
    for part, operator in _shell_parts(command):
        if operator not in ("", ";", "&&", "\n"):
            return [], False
        if not part.strip(" \t"):
            continue
        lexer = shlex.shlex(part, posix=True)
        lexer.whitespace = " \t"
        lexer.whitespace_split = True
        lexer.commenters = ""
        commands.append((list(lexer), operator))

    if commands and commands[0] == (["pwd"], "&&"):
        commands.pop(0)
    if len(commands) == 1:
        return commands[0][0], False
    if len(commands) != 2:
        return [], False

    # Even after &&, the next command could supply the pinned body.
    # Only accept a successor that cannot contribute any output.
    (words, _), (later, _) = commands
    if not words or words[1:-1] not in ([], ["--"]) or words[0] not in ("cat", "/bin/cat", "/usr/bin/cat"):
        return [], False
    if later not in (["true"], ["false"], [":"]):
        return [], False
    return words, True


def _command_args(command, *, require_leading_cat=False):
    """Accept one identifiable file operand, preserving quoted filenames."""
    leading_cat = False
    try:
        if isinstance(command, str):
            command, leading_cat = _shell_words(command)
        if not isinstance(command, list) or not all(isinstance(arg, str) for arg in command):
            return [], None
        if (
            len(command) == 3
            and command[0] in ("bash", "sh", "/bin/bash", "/bin/sh", "/usr/bin/bash", "/usr/bin/sh")
            and command[1] in ("-c", "-lc")
        ):
            command, leading_cat = _shell_words(command[2])
    except ValueError:
        return [], None
    if len(command) < 2 or (require_leading_cat and not leading_cat):
        return [], None
    program, *options, file = command
    name = Path(program).name
    if program not in (name, "/bin/" + name, "/usr/bin/" + name):
        return [], None
    if name == "cat" and options in ([], ["--"]):
        return [file], (name, *options)
    if name in ("head", "tail") and (
        not options or (len(options) == 2 and options[0] == "-n" and options[1].isdigit())
    ):
        return [file], (name, *options)
    if name == "sed" and len(options) == 2 and options[0] == "-n":
        if re.fullmatch(r"[0-9]+,(?:[0-9]+|\$)p", options[1]):
            return [file], (name, *options)
    return [], None


def _request_args(request):
    """Return candidate paths and the shell program and options, if any."""
    try:
        data = json.loads(request)
    except json.JSONDecodeError:
        if request.startswith("/") and not re.match(r"^/(?:usr/)?bin/(?:cat|head|tail|sed|bash|sh)[ \t]", request):
            return [request], None
        return _command_args(request)
    if isinstance(data, dict):
        keys = data.keys() & {"cmd", "command", "path", "file_path"}
        if len(keys) != 1:
            return [], None
        key = keys.pop()
        if key in ("cmd", "command"):
            return _command_args(data[key])
        return [data[key]], None
    if isinstance(data, str):
        return [data], None
    return _command_args(data)


def _has_path(args, path):
    # Normalize redundant separators and . without crossing possible symlinks.
    expected = Path(path)
    return any(
        isinstance(arg, str)
        and arg.endswith("/" + expected.name)
        and Path(arg) == expected
        for arg in args
    )


def _command_read(item, path, content):
    """A later command can fail after cat delivered the entire pinned file."""
    command = item.get("command", "")
    output = item.get("aggregated_output") or ""
    body = content.strip()
    if not body or body not in output:
        return False
    failed = item.get("exit_code") != 0
    if failed and (not item.get("exit_code") or not output.startswith(content)):
        return False
    files, _ = _command_args(command, require_leading_cat=failed)
    return _has_path(files, path)


def _read_rollout(home, sid):
    if not re.fullmatch(r"[a-zA-Z0-9-]+", sid):
        raise ValueError("session ID")
    base = Path(home) / ".codex/sessions"
    (trace,) = base.rglob(f"*-{sid}.jsonl")
    if not trace.resolve().is_relative_to(Path(home).resolve()):
        raise ValueError("trace path")
    rows = [json.loads(line) for line in trace.read_bytes().splitlines()]
    (meta,) = [r["payload"] for r in rows if r["type"] == "session_meta"]
    if meta.get("id", meta.get("session_id")) != sid:
        raise ValueError("session identity")
    return rows


def _verify_messages(items, evidence, prompt):
    if instruction_hashes(items) != evidence.get("instructions", []):
        raise ValueError("session instructions changed")
    messages = [
        (i["role"], c.get("text", ""))
        for i in items
        if i["type"] == "message"
        for c in i["content"]
        if c.get("type") == "input_text"
    ]
    (block,) = [t for role, t in messages if role == "developer" and "<skills_instructions>" in t]
    if inventory(block) != evidence["visible"]:
        raise ValueError("skill inventory")
    user = [t for role, t in messages if role == "user"]
    prompts = [
        text
        for text in user
        if text == prompt
        or not text.startswith(
            ("# AGENTS.md ", "<environment_context>", "<skill>", "<permissions instructions>")
        )
    ]
    if prompts != [prompt]:
        raise ValueError("prompt")
    injected = {}
    for role, text in messages:
        if role not in ("user", "developer") or text == prompt or not text.startswith("<skill>"):
            continue
        # Codex injects the selected skill's name and absolute path before
        # its body. Read only that identity header, not examples in the body.
        identity = re.match(r"<skill>\s*<name>([^<]+)</name>\s*<path>([^<]+)</path>", text)
        if not identity or evidence["visible"].get(identity[1]) != identity[2]:
            raise ValueError("unexpected injected skill")
        injected.setdefault(identity[1], []).append(text[identity.end():])
    return injected


def _verify_completion(rows, events, sid, context):
    (complete,) = [
        r["payload"]
        for r in rows
        if r["type"] == "event_msg" and r["payload"]["type"] == "task_complete"
    ]
    if (
        not context.get("turn_id")
        or complete.get("turn_id") != context["turn_id"]
        or events[0].get("thread_id") != sid
        or events[-1]["type"] != "turn.completed"
        or any(e["type"] in ("turn.failed", "error") for e in events)
    ):
        raise ValueError("incomplete turn")


def _tool_activity(rows, items, result):
    calls = {}
    incomplete = any(row["type"] == "compacted" for row in rows)
    outputs = {}
    failed_outputs = set()
    for item in items:
        kind = item["type"]
        if kind in ("function_call", "custom_tool_call"):
            incomplete |= item["call_id"] in calls
            calls[item["call_id"]] = item
            result["actions"].append(item["name"])
        elif kind in ("function_call_output", "custom_tool_call_output"):
            incomplete |= item["call_id"] in outputs or "output" not in item
            if item.get("status") == "failed":
                failed_outputs.add(item["call_id"])
            outputs[item["call_id"]] = str(item.get("output", ""))
        elif kind.endswith(("_call", "_call_output")):
            incomplete = True
    result["trace_complete"] = (
        not incomplete
        and calls.keys() == outputs.keys()
        and not any("truncated" in output.lower() for output in outputs.values())
    )
    reads = []
    for cid, call in calls.items():
        request = str(call.get("arguments", call.get("input", "")))
        output = outputs.get(cid, "")
        failed = cid in failed_outputs or call.get("status") == "failed"
        args, command = _request_args(request)
        reader = call["name"] in ("open", "read", "read_file", "open_file", "Read")
        shell = call["name"] in ("exec_command", "shell", "shell_command", "local_shell")
        if not (reader or (shell and command)):
            args = []
        reads.append((request, args, command, output, failed))
    return reads


def _pinned_content(home, trees, path):
    file = Path(home) / path.removeprefix("/home/")
    if not file.resolve().is_relative_to(Path(home).resolve()):
        raise ValueError("skill path")
    data = file.read_bytes()
    (root,) = [r for r in trees if path.startswith(r + "/")]
    if hashlib.sha256(data).hexdigest() != trees[root][path[len(root) + 1 :]][0]:
        raise ValueError("skill contents changed")
    return data.decode()


def _activation(path, content, injections, commands, reads, complete, paths):
    body = content.strip()
    if body and any(body in text for text in injections):
        return "loaded"
    uncertain = not complete or bool(injections)

    def ambiguous(request, args, output):
        return (
            path in request
            or _has_path(args, path)
            or (body and body in output)
            or ("SKILL.md" in request and not any(_has_path(args, p) for p in paths))
        )

    failed_commands = set()
    for item in commands:
        if _command_read(item, path, content):
            return "loaded"
        # A complete rollout can still omit the corresponding tool call.
        command = item.get("command", "")
        files, operation = _command_args(command)
        if item.get("exit_code") != 0 and _has_path(files, path):
            failed_commands.add(operation)
        if ambiguous(str(command), files, item.get("aggregated_output") or ""):
            uncertain = True
    for request, args, operation, output, failed in reads:
        # CLI and rollout records lack a shared ID. Match failures by
        # operand and operation while allowing independently successful retries.
        if _has_path(args, path) and body and body in output and not failed:
            metadata = output.replace(body, "")
            statuses = re.findall(r"(?:exit code|exited with code) (-?\d+)\b", metadata, re.IGNORECASE)
            if all(code == "0" for code in statuses) and (statuses or operation not in failed_commands):
                return "loaded"
        if ambiguous(request, args, output):
            uncertain = True
    return "unverified" if uncertain else "unused"


def _activation_targets(evidence):
    targets = {
        part["skill"]
        for parts in evidence["rules"].values()
        for part in parts
        if part["kind"] == "trace" and "skill" in part
    }
    if evidence["invoked"]:
        targets.add(evidence["invoked"])
    return targets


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
        rows = _read_rollout(job.home, sid)
        (context,) = [r["payload"] for r in rows if r["type"] == "turn_context"]
        result.update(actual_model=context["model"], actual_effort=context["effort"])
        if (context["model"], context["effort"]) != (job.model, job.effort):
            raise ValueError("model or effort")
        items = [r["payload"] for r in rows if r["type"] == "response_item"]
        injected = _verify_messages(items, evidence, args[1])
        events = attempt["events"]
        _verify_completion(rows, events, sid, context)
        reads = _tool_activity(rows, items, result)
        commands = [
            e["item"]
            for e in events
            if e["type"] == "item.completed"
            and e.get("item", {}).get("type") == "command_execution"
        ]
        targets = _activation_targets(evidence)
        for name, path in evidence["visible"].items():
            # Check every installed entry point even when its activation is irrelevant.
            content = _pinned_content(job.home, evidence["trees"], path) if path.startswith("/home/") else None
            if name not in targets:
                continue
            if content is None:
                result["activation"][name] = "unverified"
                continue
            result["activation"][name] = _activation(
                path, content, injected.get(name, []), commands, reads,
                result["trace_complete"], evidence["visible"].values(),
            )
        result["status"] = "completed"
    except (ValueError, KeyError, IndexError, AttributeError, TypeError, OSError) as exc:
        result["error"] = str(exc) if type(exc) is ValueError else type(exc).__name__
    return result
