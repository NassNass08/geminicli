"""Fonctions partagées par les hooks du kit (bibliothèque standard uniquement).

Deux zones : le code du kit (EXTENSION, le clone, jamais modifié à la main) et le projet (chaque repo :
GEMINI.md, .gemini/protected-files.txt, .gemini/protected-branches.txt). Aucune donnée locale sur le poste.
"""
import fnmatch
import json
import os
import sys
from pathlib import Path

EXTENSION = Path(__file__).resolve().parent.parent
DEFAULTS = EXTENSION / "hooks" / "defaults"


def init_utf8():
    """Windows : les accents des messages doivent arriver intacts à Gemini CLI."""
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def log(message):
    print(message, file=sys.stderr)


def ok(sortie=None):
    """Laisse passer : stdout = JSON uniquement, code 0."""
    print(json.dumps(sortie or {}, ensure_ascii=False))
    sys.exit(0)


def bloquer(message):
    print(message, file=sys.stderr)
    sys.exit(2)




def lire_entree():
    """JSON reçu sur stdin, ou {} s'il est absent ou illisible (un hook ne plante jamais là-dessus)."""
    try:
        brut = sys.stdin.buffer.read().decode("utf-8-sig")
        return json.loads(brut) if brut.strip() else {}
    except Exception as exc:
        log(f"kit: entrée illisible ({exc})")
        return None


def chemin_cible(data):
    """Chemin visé par write_file / replace, rendu absolu par rapport au cwd de l'appel."""
    tool_input = (data or {}).get("tool_input") or {}
    for cle in ("file_path", "absolute_path", "path"):
        valeur = tool_input.get(cle)
        if isinstance(valeur, str) and valeur:
            if os.path.isabs(valeur):
                return valeur
            return os.path.join((data or {}).get("cwd") or os.getcwd(), valeur)
    return None


def lire_liste(path):
    """Lignes non vides d'un fichier de motifs ; « # » = commentaire ; fichier absent = liste vide."""
    try:
        lignes = Path(path).read_text(encoding="utf-8-sig").splitlines()
    except OSError:
        return []
    return [l.strip() for l in lignes if l.strip() and not l.strip().startswith("#")]


def racine_repo(depart):
    """Premier dossier parent (ou lui-même) qui contient .git, sinon None."""
    if not depart:
        return None
    p = Path(depart).resolve()
    for d in [p, *p.parents]:
        if (d / ".git").exists():
            return d
    return None



def normaliser(path):
    """Chemin comparable sous Windows : séparateurs /, minuscules, sans / final."""
    return os.path.normpath(os.path.abspath(str(path))).replace("\\", "/").lower().rstrip("/")


def correspond(chemin_normalise, motif):
    motif = str(motif).replace("\\", "/").lower()
    # « **/x » couvre aussi un chemin relatif qui commence directement par « x ».
    return fnmatch.fnmatch(chemin_normalise, motif) or fnmatch.fnmatch("/" + chemin_normalise, motif)
