"""Hook Gemini CLI optionnel (AfterTool, write_file|replace) : lance ruff sur le fichier Python modifié.

Erreurs ruff → stderr et code 1 (avertissement non bloquant). Sinon "{}" et code 0.
"""
import json
import os
import subprocess
import sys


def main():
    # Windows : forcer l'UTF-8 pour que les accents du message arrivent intacts à Gemini CLI.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        tool_input = data.get("tool_input") or {}
        path = next((tool_input[k] for k in ("file_path", "absolute_path", "path") if tool_input.get(k)), None)
    except Exception as exc:
        print(f"lint_python: entrée illisible ({exc})", file=sys.stderr)
        print("{}")
        return
    if not path or not path.lower().endswith(".py"):
        print("{}")
        return

    cwd = data.get("cwd") or os.getcwd()
    full = path if os.path.isabs(path) else os.path.join(cwd, path)
    try:
        root = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"], cwd=os.path.dirname(full) or cwd,
            capture_output=True, text=True, timeout=5,
        ).stdout.strip() or cwd
        result = subprocess.run(
            ["uv", "run", "ruff", "check", full], cwd=root, capture_output=True, text=True, timeout=30,
        )
    except Exception as exc:
        print(f"lint_python: ruff non lancé ({exc})", file=sys.stderr)
        sys.exit(1)

    if result.returncode != 0:
        print(f"ruff signale des erreurs dans {path} :\n{result.stdout}{result.stderr}", file=sys.stderr)
        sys.exit(1)
    print("{}")


if __name__ == "__main__":
    main()
