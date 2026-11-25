"""Hook Gemini CLI (BeforeTool, run_shell_command) : garde-fous git.

Bloque (code 2) : git push --force / -f sans --force-with-lease, git push vers une branche partagée
(protected-branches.txt à côté de ce script + <repo>/.gemini/protected-branches.txt), et --no-verify.
Sinon "{}" et code 0. Entrée illisible : on laisse passer.
"""
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_list(path):
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return set()
    return {l.strip().lower() for l in lines if l.strip() and not l.strip().startswith("#")}


def protected_branches(cwd):
    branches = read_list(HERE / "protected-branches.txt")
    start = Path(cwd or os.getcwd()).resolve()
    for p in [start, *start.parents]:
        if (p / ".git").exists():
            branches |= read_list(p / ".gemini" / "protected-branches.txt")
            break
    return branches


def block(message):
    print(message, file=sys.stderr)
    sys.exit(2)


def tokens(segment):
    try:
        return shlex.split(segment, posix=True)
    except ValueError:
        return segment.split()


def current_branch(cwd):
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=cwd or None, capture_output=True, text=True, timeout=5,
        )
        return out.stdout.strip() if out.returncode == 0 else None
    except Exception:
        return None


def check_push(args, cwd):
    """args = tokens après 'push'."""
    protected = protected_branches(cwd)
    force_lease = any(a.startswith("--force-with-lease") for a in args)
    force = any(a == "--force" or (re.fullmatch(r"-[A-Za-z]+", a) and "f" in a) for a in args)
    if force and not force_lease:
        block("Push forcé refusé : utilise `git push --force-with-lease`, jamais `--force` ni `-f`.")

    positional = [a for a in args if not a.startswith("-")]
    refspecs = positional[1:]  # le premier positionnel est le remote
    if refspecs:
        for ref in refspecs:
            dest = ref.lstrip("+").split(":")[-1].replace("refs/heads/", "")
            if dest.lower() in protected:
                block(
                    f"Push vers la branche partagée `{dest}` refusé : passe par une merge request. "
                    "Pour annuler un commit sur une branche partagée, utilise `git revert`."
                )
    else:
        branch = current_branch(cwd)
        if branch and branch.lower() in protected:
            block(f"Push refusé : la branche courante `{branch}` est une branche partagée. Passe par une merge request.")


def main():
    # Windows : forcer l'UTF-8 pour que les accents du message arrivent intacts à Gemini CLI.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        command = (data.get("tool_input") or {}).get("command") or ""
    except Exception as exc:
        print(f"guard_git_push: entrée illisible ({exc})", file=sys.stderr)
        print("{}")
        return

    if "--no-verify" in command:
        block("`--no-verify` refusé : les hooks git (ruff, etc.) ne se contournent pas sans demande explicite de l'utilisateur.")

    for segment in re.split(r"&&|\|\||;|\||\n", command):
        t = tokens(segment)
        if "git" in t and "push" in t:
            i = t.index("push")
            if t.index("git") < i:
                check_push(t[i + 1:], data.get("cwd"))

    print("{}")


if __name__ == "__main__":
    main()
