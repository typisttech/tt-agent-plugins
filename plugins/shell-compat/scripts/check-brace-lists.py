import json
import re
import sys


FILE_COMMANDS = {
    "cat", "cp", "diff", "head", "ls", "mkdir", "mv", "rm", "rmdir", "stat",
    "tail", "touch", "wc",
}
# Recognize words of one simple command. Quoted and escaped segments stay intact
# so only entirely unquoted words can match the brace list.
WORD = re.compile(r"""(?:[^ \t;|&<>()$'"`\\#]|'[^']*'|"(?:[^"$`\\]|\\.)*"|\\.)+""")
PATH_LIST = re.compile(r"((?:~/)?[\w./-]*)\{([\w./-]+(?:,[\w./-]+)+)\}([\w./-]*)", re.ASCII)


def brace_list(command):
    command = command.strip(" \t\r\n")
    if "\n" in command or "\r" in command:
        return None

    words = []
    end = 0
    for word in WORD.finditer(command):
        if command[end:word.start()].strip(" \t"):
            return None
        words.append(word.group())
        end = word.end()
    if words[:1] == ["rtk"]:
        words = words[1:]
        if words[:1] == ["read"]:
            words[0] = "cat"
    if command[end:] or not words or words[0] not in FILE_COMMANDS:
        return None

    for word in words[1:]:
        match = PATH_LIST.fullmatch(word)
        if match:
            prefix, alternatives, suffix = match.groups()
            paths = " ".join(prefix + item + suffix for item in alternatives.split(","))
            return word, paths
    return None


def main():
    try:
        event = json.load(sys.stdin)
        tool_input = event["tool_input"]
        command = tool_input["command"]
        if event["tool_name"] != "Bash" or tool_input.get("shell") or not isinstance(command, str):
            return
    except (ValueError, KeyError, TypeError):
        return

    match = brace_list(command)
    if match:
        word, paths = match
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": (
                f"This shell passes `{word}` as one literal argument. "
                f"Retry with `{paths}` as separate arguments, or quote `{word}` "
                "to pass it literally."
            ),
        }}))


if __name__ == "__main__":
    main()
