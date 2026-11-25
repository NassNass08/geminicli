"""Hook Gemini CLI (BeforeTool, write_file|replace) : bloque l'écriture des fichiers protégés.

Motifs : protected-files.txt (à côté de ce script) + <repo>/.gemini/protected-files.txt du repo
qui contient le fichier visé.
Entrée : JSON sur stdin (tool_name, tool_input, cwd...). Sortie : "{}" et code 0 pour laisser passer,
message sur stderr et code 2 pour bloquer. Toute erreur de lecture laisse passer (code 0).
"""
import fnmatch
import json
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
PATTERNS_FILE = os.path.join(HERE, "protected-files.txt")
MIGRATION_PATTERN = "**/alembic/versions/*.py"


def normalize(path):
    return path.replace("\\", "/").lower()


def matches(path, pattern):
    pattern = normalize(pattern)
    # "**/x" doit aussi couvrir un chemin relatif qui commence directement par "x".
    return fnmatch.fnmatch(path, pattern) or fnmatch.fnmatch("/" + path, pattern)


def read_list(path):
    try:
        with open(path, encoding="utf-8") as f:
            return [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]
    except FileNotFoundError:
        return []
    except OSError as exc:
        print(f"protect_files: {path} illisible ({exc})", file=sys.stderr)
        return []


def repo_root(start):
    for p in [start, *start.parents]:
        if (p / ".git").exists():
            return p
    return None


def load_patterns(full):
    patterns = read_list(PATTERNS_FILE)
    root = repo_root(Path(full).parent)
    if root:
        patterns += read_list(root / ".gemini" / "protected-files.txt")
    return patterns


def target_path(data):
    tool_input = data.get("tool_input") or {}
    for key in ("file_path", "absolute_path", "path"):
        value = tool_input.get(key)
        if isinstance(value, str) and value:
            return value
    return None


def block(path, reason):
    print(
        f"Fichier protégé : {path} ({reason}). Demande l'accord de l'utilisateur et explique pourquoi "
        "la modification est nécessaire ; s'il accepte, il désactivera le hook ou retirera le motif.",
        file=sys.stderr,
    )
    sys.exit(2)


def main():
    # Windows : forcer l'UTF-8 pour que les accents du message arrivent intacts à Gemini CLI.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        path = target_path(data)
    except Exception as exc:  # JSON invalide : ne pas bloquer
        print(f"protect_files: entrée illisible ({exc})", file=sys.stderr)
        print("{}")
        return
    if not path:
        print("{}")
        return

    full = path if os.path.isabs(path) else os.path.join(data.get("cwd") or os.getcwd(), path)
    norm = normalize(full)

    for pattern in load_patterns(full):
        if matches(norm, pattern):
            block(path, f"motif {pattern}")

    if matches(norm, MIGRATION_PATTERN) and os.path.exists(full):
        block(path, "migration Alembic existante : crée une nouvelle migration au lieu de la modifier")

    print("{}")


if __name__ == "__main__":
    main()
