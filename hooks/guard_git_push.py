"""Hook BeforeTool (run_shell_command) : garde-fous git.

Bloque (code 2) : git push --force / -f sans --force-with-lease ; git push vers une branche partagée ;
toute commande avec --no-verify. Branches partagées fusionnées depuis deux sources :
hooks/defaults/protected-branches.txt (kit) et <repo>/.gemini/protected-branches.txt (repo). Entrée illisible : on laisse passer.
"""
import re
import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _commun import DEFAULTS, init_utf8, lire_entree, lire_liste, ok, racine_repo  # noqa: E402


def protected_branches(cwd):
    branches = lire_liste(DEFAULTS / "protected-branches.txt")
    repo = racine_repo(cwd)
    if repo:
        branches += lire_liste(repo / ".gemini" / "protected-branches.txt")
    return {b.lower() for b in branches}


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
            if dest.upper() == "HEAD":  # « git push origin HEAD » pousse la branche courante
                dest = current_branch(cwd) or dest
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
    init_utf8()
    data = lire_entree()
    command = ((data or {}).get("tool_input") or {}).get("command") or ""
    if "--no-verify" in command:
        block("`--no-verify` refusé : les hooks git (ruff, etc.) ne se contournent pas sans demande explicite de l'utilisateur.")
    for segment in re.split(r"&&|\|\||;|\||\n", command):
        t = tokens(segment)
        if "git" in t and "push" in t:
            i = t.index("push")
            if t.index("git") < i:
                check_push(t[i + 1:], (data or {}).get("cwd"))
    ok()


if __name__ == "__main__":
    main()
