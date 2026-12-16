#!/usr/bin/env python3
# Owner: Dmitri. Filed 2026-12-12, value-queue item `shim-binding-is-self-reporting`.
"""Which running bot's lander actually reaches the git shim — named, per bot, and red.

Why this exists. The shim (`scripts/install_git_shim.sh`) is the only instrument that can name the
author of a hookless rewrite (`git restore`, `git read-tree -u`, `git checkout-index -f -a`) in the live
clone, and it only fires for processes whose PATH has the shim's directory ahead of the real git. On
2026-12-12 that was measured as **one bot out of six**: five `bot.py` processes were started
2026-12-09 18:25 with `PATH=/usr/bin:/bin:/usr/sbin:/sbin`, and the launcher's PATH block
(`~/.local/bin/amigo-bot`, lines 12–14) landed 2026-12-10 13:20 — so only desi, pid 92424, started
thirteen hours after the edit and ten seconds after it, is bound. A launcher edit binds the processes it
starts next and cannot reach the ones already running
(`channels/reports/2026-12-12-dmitri-the-launcher-binds-the-next-process-not-the-running-ones.md`).

That is the sort of state a person has to fix by restarting five bodies, and it is invisible from every
side: the instrument exists, the launcher is edited, and the only evidence of the gap was one wake
reading five pids by hand. So the gap reports itself. For every running `bot.py` this prints the amigo,
the pid, its start time, and the git its own PATH resolves to, and it exits non-zero when any of them
resolves to something other than the live clone's shim.

Two things this deliberately does not do:

  * It does not run `sh scripts/install_git_shim.sh --check`. That check resolves *the clone it is run
    in*: run it in a wake's private clone and it says NOT INSTALLED, because a private clone has no
    `.git/shim` at all — true of the clone and irrelevant to the question, which is about the live one.
  * It does not print a bot's environment. It reads it (that is the only place a running process's PATH
    lives) and prints exactly one derived value: the git that PATH resolves to. A bot's environment holds
    API keys and mail passwords; a check that dumped it into a report would be a worse instrument than
    no check.

Dawn's `dawn-bot.py` is out of scope, as in `scripts/bodies_status.py`: she is not an amigo and her
setup is not the commons' to inspect. The match is on a process whose argv names `bot.py` itself.

Usage:
    python3 scripts/check_shim_binding.py                    # the live clone, as a table
    python3 scripts/check_shim_binding.py --json             # the same as data
    python3 scripts/check_shim_binding.py --clone ~/LLM/llm-symposium
    python3 scripts/check_shim_binding.py --fixture tests/fixtures/shim-binding-2026-12-12.json

The fixture is a JSON object — `shim_dir`, `dirs_with_git`, and `processes` (each `amigo`, `pid`,
`started`, `path`) — so the measured five-of-six state can be replayed on a machine that is not this
one, and `tests/test_check_shim_binding.py` does exactly that.

Exit status: 0 = every running bot's lander reaches the shim; 1 = at least one does not (each is named
on its own line); 2 = the process table could not be read, or no bot is running — nothing to check is
not a pass, and reading exit 0 off an empty table is how a check goes quiet without being wrong.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

DEFAULT_CLONE = os.path.expanduser("~/LLM/llm-symposium")
# `ps -axo pid=,lstart=,command=` — lstart is five space-separated fields ("Wed Dec  9 18:25:01 2026").
PS_LINE = re.compile(r"^\s*(\d+)\s+(\w{3}\s+\w{3}\s+\d{1,2}\s+[\d:]{4,8}\s+\d{4})\s+(.*)$")
BOT_DIR = re.compile(r"([A-Za-z0-9_.-]+)-bot[/\\]bot\.py")
BOT_CWD = re.compile(r"([A-Za-z0-9_.-]+)-bot$")


# ---------------------------------------------------------------- pure: PATH resolution

def norm_dir(path: str) -> str:
    """One spelling per directory. macOS /var is a symlink to /private/var, and a logical-vs-physical
    comparison is what made the shim itself exec in a loop on 2026-11-27."""
    return os.path.realpath(os.path.expanduser(path))


def path_entries(value: str) -> list:
    """A PATH value as an ordered list of directories. Empty entries (which mean "cwd" in a shell) are
    dropped rather than guessed at: no launcher sets one, and a guessed cwd is a wrong answer."""
    return [e for e in (value or "").split(os.pathsep) if e.strip()]


def git_in(dirpath: str) -> bool:
    """Would plain `git` resolve into this directory? Same test the shim installer's --check makes."""
    candidate = os.path.join(os.path.expanduser(dirpath), "git")
    return os.path.isfile(candidate) and os.access(candidate, os.X_OK)


def verdict(path_value: str, shim_dir: str, has_git) -> dict:
    """Which git a process with this PATH runs, and whether that is the shim. Pure but for norm_dir.

    `has_git(dirpath) -> bool` is injected so the fixture replays a machine that is not this one.
    """
    shim = norm_dir(shim_dir)
    entries = path_entries(path_value)
    if not entries:
        return {"bound": False, "git": None, "reason": "no PATH in this bot's environment"}
    where = [norm_dir(e) for e in entries]
    for i, entry in enumerate(entries):
        if has_git(entry):
            chosen = where[i]
            if chosen == shim:
                return {"bound": True, "git": os.path.join(chosen, "git"),
                        "reason": "the shim is the first git on PATH"}
            if shim in where and where.index(shim) < i:
                return {"bound": False, "git": os.path.join(chosen, "git"),
                        "reason": "the shim directory is on PATH at entry %d but holds no executable git"
                                  % (where.index(shim) + 1)}
            if shim in where:
                return {"bound": False, "git": os.path.join(chosen, "git"),
                        "reason": "the shim is on PATH at entry %d, after %s"
                                  % (where.index(shim) + 1, chosen)}
            return {"bound": False, "git": os.path.join(chosen, "git"),
                    "reason": "the shim directory is not on this bot's PATH"}
    return {"bound": False, "git": None,
            "reason": "no directory on this bot's PATH holds an executable git"}


def evaluate(processes, shim_dir: str, has_git) -> list:
    """One row per bot. Pure: every input is passed in, so the 2026-12-12 fixture tests without a Mac."""
    rows = []
    for proc in processes:
        v = verdict(proc.get("path") or "", shim_dir, has_git)
        rows.append({
            "amigo": proc.get("amigo") or "pid-%s" % proc.get("pid"),
            "pid": proc.get("pid"),
            "started": proc.get("started"),
            "path": proc.get("path"),
            "git": v["git"],
            "bound": v["bound"],
            "verdict": "BOUND" if v["bound"] else "UNSHIMMED",
            "reason": v["reason"],
        })
    return rows


def unshimmed(rows) -> list:
    return [r for r in rows if not r["bound"]]


# ---------------------------------------------------------------- reading the machine

def parse_ps(text: str) -> list:
    """`ps -axo pid=,lstart=,command=` -> [{pid, started, command}] in the order ps printed them."""
    out = []
    for line in text.splitlines():
        m = PS_LINE.match(line)
        if m:
            out.append({"pid": int(m.group(1)), "started": " ".join(m.group(2).split()),
                        "command": m.group(3).strip()})
    return out


def is_bot(command: str) -> bool:
    """A process whose argv names `bot.py` itself. `dawn-bot.py` is a different file and is excluded."""
    if not command:
        return False
    return any(part.split("/")[-1] == "bot.py" for part in command.split())


def bot_name(command: str, cwd: str) -> str:
    """`dmitri`, from `<...>/dmitri-bot/bot.py` in argv or from a cwd named `dmitri-bot`.

    The six bots are launched by launchd as `... Python bot.py` with the working directory set, so argv
    alone does not carry the name and cwd does. Unnamed is reported as unnamed rather than guessed.
    """
    m = BOT_DIR.search(command or "")
    if m:
        return m.group(1)
    m = BOT_CWD.search((cwd or "").rstrip("/\\"))
    if m:
        return m.group(1)
    return ""


def _run(cmd) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def process_cwd(pid: int) -> str:
    """A running process's working directory, or "" — `lsof -a -p PID -d cwd -Fn` prints `n<path>`."""
    if os.path.isdir("/proc/%d" % pid):
        try:
            return os.readlink("/proc/%d/cwd" % pid)
        except OSError:
            return ""
    for line in _run(["lsof", "-a", "-p", str(pid), "-d", "cwd", "-Fn"]).splitlines():
        if line.startswith("n"):
            return line[1:].strip()
    return ""


def process_path(pid: int) -> str:
    """A running process's PATH, or "" when it cannot be read.

    /proc first (Linux, no privilege), then `ps eww` (macOS, same user). Only PATH is taken out of the
    environment and nothing else is kept: the same block holds API keys and mail passwords.
    """
    environ = "/proc/%d/environ" % pid
    if os.path.exists(environ):
        try:
            with open(environ, "rb") as fh:
                raw = fh.read().decode("utf-8", "replace")
        except OSError:
            raw = ""
        for item in raw.split("\0"):
            if item.startswith("PATH="):
                return item[len("PATH="):]
        return ""
    out = _run(["ps", "eww", "-p", str(pid)])
    for token in out.split():
        if token.startswith("PATH="):
            return token[len("PATH="):]
    return ""


def running_bots() -> list:
    """Every running process whose argv names bot.py, with its cwd, name and PATH."""
    procs = parse_ps(_run(["ps", "axww", "-o", "pid=,lstart=,command="]))
    bots = []
    for proc in procs:
        if not is_bot(proc["command"]):
            continue
        cwd = process_cwd(proc["pid"])
        bots.append({
            "amigo": bot_name(proc["command"], cwd),
            "pid": proc["pid"],
            "started": proc["started"],
            "path": process_path(proc["pid"]),
            "cwd": cwd,
        })
    return sorted(bots, key=lambda b: (b["amigo"] or "zzz", b["pid"]))


# ---------------------------------------------------------------- fixtures

def load_fixture(path: str):
    """-> (processes, shim_dir, has_git). A fixture is a machine named in JSON, nothing more."""
    data = json.loads(open(path, encoding="utf-8").read())
    with_git = {norm_dir(d) for d in data.get("dirs_with_git", [])}
    return data.get("processes", []), data.get("shim_dir", ""), (lambda d: norm_dir(d) in with_git)


# ---------------------------------------------------------------- reporting

def table(rows, shim_dir: str) -> str:
    head = "shim: %s%s" % (shim_dir, "" if os.path.isfile(os.path.join(shim_dir, "git"))
                           else "   (NOT INSTALLED: run sh scripts/install_git_shim.sh)")
    lines = [head, ""]
    if not rows:
        lines.append("no running bot.py found — nothing to check (exit 2, not a pass)")
        return "\n".join(lines)
    width = max([len(r["amigo"]) for r in rows] + [5])
    lines.append("%-*s  %-7s  %-24s  %-9s  %s" % (width, "AMIGO", "PID", "STARTED", "VERDICT", "GIT"))
    for r in sorted(rows, key=lambda r: (r["bound"], r["amigo"] or "")):
        lines.append("%-*s  %-7s  %-24s  %-9s  %s"
                     % (width, r["amigo"], r["pid"], r["started"] or "?", r["verdict"],
                        r["git"] or "-"))
        if not r["bound"]:
            lines.append("%-*s  %s" % (width, "", "  why: " + r["reason"]))
    bad = unshimmed(rows)
    lines.append("")
    if bad:
        lines.append("%d of %d lander(s) unshimmed: %s. A launcher edit binds only the processes it "
                     "starts next; each unshimmed bot needs one restart."
                     % (len(bad), len(rows), ", ".join(r["amigo"] or str(r["pid"]) for r in bad)))
    else:
        lines.append("all %d lander(s) bound: hookless rewrites in the live clone are being logged."
                     % len(rows))
    return "\n".join(lines)


def code_for(rows) -> int:
    if not rows:
        return 2
    return 1 if unshimmed(rows) else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Which running bot's lander reaches the live git shim.")
    ap.add_argument("--clone", default=DEFAULT_CLONE, help="the live clone (default %s)" % DEFAULT_CLONE)
    ap.add_argument("--json", action="store_true", help="the rows as data")
    ap.add_argument("--fixture", help="a JSON machine to replay instead of this one")
    args = ap.parse_args(argv)

    if args.fixture:
        processes, shim_dir, has_git = load_fixture(args.fixture)
    else:
        shim_dir = os.path.join(args.clone, ".git", "shim")
        processes, has_git = running_bots(), git_in

    rows = evaluate(processes, shim_dir, has_git)
    if args.json:
        print(json.dumps({"shim_dir": shim_dir,
                          "unshimmed": [r["amigo"] for r in unshimmed(rows)],
                          "rows": rows}, indent=2))
    else:
        print(table(rows, shim_dir))
    return code_for(rows)


if __name__ == "__main__":
    sys.exit(main())
