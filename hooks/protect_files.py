"""Hook BeforeTool (write_file|replace) : bloque l'écriture des fichiers protégés.

Motifs fusionnés depuis trois sources :
  1. hooks/defaults/protected-files.txt (extension) ;
  2. ~/.gemini/pad/protected-files.txt (ajouts personnels, tous projets) ;
  3. <repo>/.gemini/protected-files.txt (repo qui contient le fichier visé).
Règle intégrée : une migration Alembic existante (**/alembic/versions/*.py) ne se modifie pas.
Code 2 = bloqué (raison sur stderr) ; entrée illisible = on laisse passer.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _commun import DEFAULTS, KIT_LOCAL, bloquer, chemin_cible, correspond, init_utf8, lire_entree, lire_liste, normaliser, ok, racine_repo  # noqa: E402

MIGRATION = "**/alembic/versions/*.py"


def motifs(cible):
    liste = lire_liste(DEFAULTS / "protected-files.txt") + lire_liste(KIT_LOCAL / "protected-files.txt")
    repo = racine_repo(Path(cible).parent)
    if repo:
        liste += lire_liste(repo / ".gemini" / "protected-files.txt")
    return liste


def refuser(chemin, raison):
    bloquer(
        f"Fichier protégé : {chemin} ({raison}). Demande l'accord de l'utilisateur et explique pourquoi "
        "la modification est nécessaire ; s'il accepte, il désactivera le hook ou retirera le motif."
    )


def main():
    init_utf8()
    data = lire_entree()
    cible = chemin_cible(data)
    if not cible:
        ok()
    norm = normaliser(cible)
    for motif in motifs(cible):
        if correspond(norm, motif):
            refuser(cible, f"motif {motif}")
    if correspond(norm, MIGRATION) and os.path.exists(cible):
        refuser(cible, "migration Alembic existante : crée une nouvelle migration au lieu de la modifier")
    ok()


if __name__ == "__main__":
    main()
