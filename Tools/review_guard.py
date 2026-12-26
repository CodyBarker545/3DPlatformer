"""Lets the code-reviewer agent run only commands that read. Claude Code calls this before each of its Bash commands.

Set up in .claude/agents/code-reviewer.md. Exit code 2 blocks the command and shows the reason to the agent.
"""
import json
import re
import shlex
import sys

GIT = {"diff", "show", "status", "log", "ls-files", "blame", "grep", "rev-parse", "merge-base"}
READERS = {"ls", "cat", "head", "tail", "wc", "grep"}


def allowed(command):
    if re.search(r"[;&|<>`\n\r]|\$\(", command):
        return False  # One plain command at a time: no chains, pipes or writing to files.
    try:
        words = shlex.split(command)
    except ValueError:
        return False
    if not words:
        return False
    if words[0] == "git":
        if len(words) < 2 or words[1] not in GIT:
            return False
        # These write a file or start another program.
        return not any(w.startswith(("--output", "--ext-diff", "--textconv", "--open-files-in-pager", "-O")) for w in words[2:])
    if words[0] == "python":
        return words[1:2] == ["Tools/run_checks.py"]
    return words[0] in READERS


if __name__ == "__main__":
    try:
        command = json.load(sys.stdin)["tool_input"]["command"]
    except (ValueError, KeyError, TypeError):
        command = ""
    if not allowed(command):
        print("Blocked: the reviewer only reads. Use one plain command (no pipes or chains): git diff, show, status, log, "
              "blame, ls-files or grep; ls, cat, head, tail, wc; or python Tools/run_checks.py.", file=sys.stderr)
        sys.exit(2)
