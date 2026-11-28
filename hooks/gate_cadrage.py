"""Hook BeforeTool (write_file|replace) : pas de code pendant un cadrage non validé.

Actif seulement si l'option garde_fou_cadrage est activée (~/.gemini/pad/options.md).
État : ~/.gemini/pad/etat-cadrage.json {"statut": "aucun|en_cadrage|validé", "cadrage": ..., "depuis": ...}.
Si statut = en_cadrage, seules ces écritures sont autorisées :
  - sous la racine des US du repo courant (racine_specs de <repo>/.gemini/projet/specs.md) ;
  - sous une racine listée dans ~/.gemini/pad/racines-specs.txt (ancienne installation) ;
  - sous ~/.gemini/pad/ (options, état).
Option désactivée, état absent ou illisible, autre statut : on laisse passer.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _commun import KIT_LOCAL, bloquer, chemin_cible, dossier_projet, init_utf8, lire_entree, lire_liste, log, normaliser, ok, option_active, racine_repo  # noqa: E402


def racine_specs_du_repo(data):
    repo = racine_repo(dossier_projet(data))
    if not repo:
        return None
    for ligne in lire_liste(repo / ".gemini" / "projet" / "specs.md"):
        if "racine_specs:" in ligne:
            valeur = ligne.split("racine_specs:", 1)[1].strip().strip("`")
            return valeur or None
    return None


def sous(chemin, racine):
    return chemin == racine or chemin.startswith(racine + "/")


def main():
    init_utf8()
    if not option_active("garde_fou_cadrage"):
        ok()
    try:
        etat = json.loads((KIT_LOCAL / "etat-cadrage.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        log(f"gate_cadrage: pas de contrôle ({exc})")
        ok()
    if not isinstance(etat, dict) or etat.get("statut") != "en_cadrage":
        ok()
    data = lire_entree()
    cible = chemin_cible(data)
    if not cible:
        ok()
    autorisees = [KIT_LOCAL] + lire_liste(KIT_LOCAL / "racines-specs.txt")
    racine = racine_specs_du_repo(data)
    if racine:
        autorisees.append(racine)
    norm = normaliser(cible)
    if any(sous(norm, normaliser(r)) for r in autorisees):
        ok()
    bloquer(
        f"Cadrage en cours non validé ({etat.get('cadrage', 'chemin inconnu')}) : termine le cadrage et "
        "obtiens la validation du développeur avant d'écrire du code."
    )


if __name__ == "__main__":
    main()
