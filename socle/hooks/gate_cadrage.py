"""Hook Gemini CLI optionnel (BeforeTool, write_file|replace) : pas de code pendant un cadrage non validé.

État : ~/.gemini/kit/etat-cadrage.json {"statut": "aucun|en_cadrage|validé", "cadrage": ..., "depuis": ...}.
Si statut = en_cadrage, bloque (code 2) toute écriture hors des racines de spécifications
(~/.gemini/kit/racines-specs.txt, une par ligne) et hors de ~/.gemini/kit/.
État absent, illisible ou autre statut : on laisse passer.
"""
import json
import os
import sys
from pathlib import Path

KIT_DIR = Path(__file__).resolve().parent.parent / "kit"
ETAT = KIT_DIR / "etat-cadrage.json"
RACINES = KIT_DIR / "racines-specs.txt"


def norm(path):
    return os.path.normpath(os.path.abspath(path)).replace("\\", "/").lower().rstrip("/")


def sous(chemin, racine):
    return chemin == racine or chemin.startswith(racine + "/")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        etat = json.loads(ETAT.read_text(encoding="utf-8-sig"))
        if etat.get("statut") != "en_cadrage":
            print("{}")
            return
        data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        tool_input = data.get("tool_input") or {}
        path = next((tool_input[k] for k in ("file_path", "absolute_path", "path") if tool_input.get(k)), None)
    except Exception as exc:  # état absent ou entrée illisible : ne pas bloquer
        print(f"gate_cadrage: pas de contrôle ({exc})", file=sys.stderr)
        print("{}")
        return
    if not path:
        print("{}")
        return

    cible = norm(path if os.path.isabs(path) else os.path.join(data.get("cwd") or os.getcwd(), path))
    autorisees = [norm(KIT_DIR)]
    try:
        autorisees += [norm(l.strip()) for l in RACINES.read_text(encoding="utf-8").splitlines() if l.strip()]
    except OSError:
        pass
    if any(sous(cible, r) for r in autorisees):
        print("{}")
        return
    print(
        f"Cadrage en cours non validé ({etat.get('cadrage', 'chemin inconnu')}) : termine le cadrage et "
        "obtiens la validation du développeur avant d'écrire du code.",
        file=sys.stderr,
    )
    sys.exit(2)


if __name__ == "__main__":
    main()
