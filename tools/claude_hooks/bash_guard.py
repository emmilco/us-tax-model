#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Claude Code PreToolUse hook on Bash: refuses commands that break the project's process rules (project CLAUDE.md).

- `pgrep -f` matches the waiting shell's own command line, so a wait on it never ends. Wait on a pid, or poll
  `tools/check_all_bg.sh --status`, with a timeout.
- Review data (`.transcription/`, `.classm/`) is written only by its tools: a `cp`, `rsync`, `ditto` or `mv` whose
  target lies in it is refused (`tools/worktree_data.py` clone, fill and carry-back move it between worktrees).
  Copying out of it is allowed.
- A foreground call does not wait longer than 270 s: an agent's prompt cache lives five minutes after its last
  request, and a longer pause rewrites the whole context. Refused in the foreground: a Bash `timeout` above 270000 ms,
  and `sleep` above 270 s. A long run goes in the background (`run_in_background`, tools/check_notify.sh), and a
  wait on it is taken in steps of at most 270 s (tools/wait_step.sh). Background calls are not limited.
- A Monitor does not watch check-all state (its log, record, slots or the background runs): each line it prints wakes
  the agent, and a run queued for a slot can wait an hour. `tools/check_notify.sh` with `run_in_background` gives one
  notification when the run ends.

Text a command only writes or prints (heredoc bodies; quoted strings for the `pgrep` rule) is not judged. Reads the
hook payload on stdin; prints a deny decision, or nothing to let the call proceed.
"""
import json
import re
import shlex
import sys

PGREP_F = re.compile(r"\bpgrep\b(?:\s+-[A-Za-z]*\b)*?\s+-[A-Za-z]*f")
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?^\s*\2\s*$", re.S | re.M)
QUOTED = re.compile(r"'[^']*'|\"(?:\\.|[^\"\\])*\"")
SEGMENT = re.compile(r"&&|\|\||[;|\n&]")
COPIERS = {"cp", "rsync", "ditto", "mv"}
REVIEW_DATA = re.compile(r"(^|/)\.(transcription|classm)(/|$)")
STEP_S = 270  # the longest foreground wait: under the five minutes an agent's prompt cache lives
SLEEP = re.compile(r"\bsleep\s+(\d+(?:\.\d+)?)([smhd]?)\b")
UNIT_S = {"": 1, "s": 1, "m": 60, "h": 3600, "d": 86400}
WAIT_HELP = ("run it in the background (`run_in_background`; tools/check_notify.sh for check-all) and do other work "
             "or end the turn until the notification, or wait in steps of at most 270 s (tools/wait_step.sh); an "
             "agent's prompt cache lives five minutes, and a longer pause rewrites its whole context "
             "(project CLAUDE.md, background waits)")


def code(command):
    """The command without heredoc bodies and quoted strings: text a command only writes or prints is not run."""
    return QUOTED.sub("''", HEREDOC.sub("", command or ""))


def copy_targets(command):
    """The target path of each cp/rsync/ditto/mv in the command (heredoc bodies removed)."""
    out = []
    for seg in SEGMENT.split(HEREDOC.sub("", command or "")):
        try:
            argv = shlex.split(seg)
        except ValueError:
            continue
        while argv and ("=" in argv[0] and not argv[0].startswith("-") or argv[0] in ("sudo", "command", "nohup")):
            argv = argv[1:]
        if argv and argv[0] in COPIERS:
            paths = [a for a in argv[1:] if not a.startswith("-")]
            if len(paths) >= 2:
                out.append(paths[-1])
    return out


CHECK_STATE = re.compile(r"check[-_](all|notify|slot)|check-all-bg|check_all_bg")


def check_monitor(tool_input):
    """The reason to refuse a Monitor that watches check-all state, or None."""
    if CHECK_STATE.search(tool_input.get("command") or ""):
        return ("a Monitor on check-all state wakes the agent on every line it prints, and a queued run can wait an hour "
                "for a slot; run `tools/check_notify.sh` with `run_in_background` instead: one notification when the "
                "run ends, its record in the notification (project CLAUDE.md, background waits).")
    return None


def long_wait(tool_input):
    """The reason to refuse a foreground call that may wait longer than STEP_S seconds, or None."""
    if tool_input.get("run_in_background"):
        return None
    try:
        ms = float(tool_input.get("timeout") or 0)
    except (TypeError, ValueError):
        ms = 0
    if ms > STEP_S * 1000:
        return f"a foreground timeout of {ms / 1000:.0f} s is above {STEP_S} s; " + WAIT_HELP + "."
    for n, unit in SLEEP.findall(code(tool_input.get("command"))):
        if float(n) * UNIT_S[unit] > STEP_S:
            return f"`sleep {n}{unit}` is above {STEP_S} s; " + WAIT_HELP + "."
    return None


def decide(command):
    """The reason to refuse a command, or None."""
    if PGREP_F.search(code(command)):
        return ("`pgrep -f` matches the waiting shell's own command line, so the wait never ends. Wait on a pid "
                "(`ps -ax -o pid,command | grep ...` to find it once), or poll `tools/check_all_bg.sh --status`, "
                "always with a timeout (project CLAUDE.md, background waits).")
    into = [t for t in copy_targets(command) if REVIEW_DATA.search(t)]
    if into:
        return (f"review data is not copied by hand (target {into[0]}); use tools/worktree_data.py clone, fill or "
                "carry-back (project CLAUDE.md, worktrees).")
    return None


def main():
    payload = json.load(sys.stdin)
    tool_input = payload.get("tool_input") or {}
    if payload.get("tool_name") == "Monitor":
        why = check_monitor(tool_input)
    else:
        why = decide(tool_input.get("command", "")) or long_wait(tool_input)
    if why:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                 "permissionDecisionReason": why}}))
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        cases = {"pgrep -f check_all": True, "while pgrep -lf foo; do sleep 5; done": True, "pgrep -x node": False,
                 "pgrep node": False, "ps -ax | grep pgrep": False, "echo 'pgrep -f is banned'": False,
                 "python3 - <<'EOF'\ns = 'never pgrep -f'\nEOF\n": False,
                 "cat > x <<EOF\npgrep -f y\nEOF\npgrep -f z": True,
                 "bash -c \"pgrep -f x\"": False,
                 "cp -R ../wt/.transcription/logs .transcription/": True,
                 "cd x && rsync -a a/ \"/repo/.classm/\"": True,
                 "cp .transcription/costs.jsonl /tmp/costs.jsonl": False,
                 "mv /tmp/x.json .transcription/completeness/x.json": True,
                 "cp a b && echo .transcription": False,
                 "python3 tools/worktree_data.py carry-back wt": False,
                 "cat > n.md <<'EOF'\ncp a .transcription/\nEOF\n": False}
        bad = [c for c, want in cases.items() if bool(decide(c)) != want]
        waits = [({"command": "tools/check_all.sh", "timeout": 600000}, True),
                 ({"command": "tools/check_all.sh", "timeout": 600000, "run_in_background": True}, False),
                 ({"command": "tools/check_all.sh", "timeout": 270000}, False),
                 ({"command": "tools/check_all.sh"}, False),
                 ({"command": "sleep 300 && tools/check_all_bg.sh --status"}, True),
                 ({"command": "sleep 5m; ls"}, True),
                 ({"command": "sleep 240; tools/check_notify.sh --status", "timeout": 260000}, False),
                 ({"command": "until [ -f x ]; do sleep 30; done", "timeout": 250000}, False),
                 ({"command": "sleep 600", "run_in_background": True}, False),
                 ({"command": "echo 'sleep 900'"}, False),
                 ({"command": "ls", "timeout": "bad"}, False)]
        bad += [ti for ti, want in waits if bool(long_wait(ti)) != want]
        monitors = [({"command": "while true; do tools/check_all_bg.sh --status; sleep 5; done"}, True),
                    ({"command": "tail -f .git/worktrees/x/check-notify/log | grep --line-buffered FAIL"}, True),
                    ({"command": "until python3 tools/check_slot.py --status | grep -q free; do sleep 2; done"}, True),
                    ({"command": "tail -f server.log | grep --line-buffered ERROR"}, False)]
        bad += [ti for ti, want in monitors if bool(check_monitor(ti)) != want]
        print("bash_guard self-test: " + ("ok" if not bad else f"FAILED: {bad}"))
        sys.exit(1 if bad else 0)
    sys.exit(main())
