"""Hook AfterTool (write_file|replace) : lance ruff sur le fichier Python modifié.

Actif seulement si l'option lint_python est activée (~/.gemini/pad/options.md).
Erreurs ruff → stderr et code 1 (avertissement non bloquant). Sinon "{}" et code 0.
"""
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _commun import chemin_cible, init_utf8, lire_entree, log, ok, option_active, racine_repo  # noqa: E402


def main():
    init_utf8()
    if not option_active("lint_python"):
        ok()
    cible = chemin_cible(lire_entree())
    if not cible or not cible.lower().endswith(".py"):
        ok()
    racine = racine_repo(Path(cible).parent) or os.getcwd()
    try:
        result = subprocess.run(["uv", "run", "ruff", "check", cible], cwd=racine,
                                capture_output=True, text=True, timeout=30)
    except Exception as exc:
        log(f"lint_python: ruff non lancé ({exc})")
        sys.exit(1)
    if result.returncode != 0:
        log(f"ruff signale des erreurs dans {cible} :\n{result.stdout}{result.stderr}")
        sys.exit(1)
    ok()


if __name__ == "__main__":
    main()
