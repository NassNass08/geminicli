"""Hook SessionStart : signale une nouvelle version du Kit PAD, au plus une vérification par jour.

Ne met jamais rien à jour et ne modifie jamais le clone. Toute erreur (réseau, Git absent,
identifiants) : silence (code 0), détail sur stderr. Cache : ~/.gemini/pad/verification-version.json.
Le dépôt interrogé est celui d'origine du clone (git fetch sans URL).
"""
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _commun import EXTENSION, KIT_LOCAL, init_utf8, log, ok, option_active  # noqa: E402

CACHE = KIT_LOCAL / "verification-version.json"


def version_tuple(texte):
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", (texte or "").strip())
    return tuple(int(x) for x in m.groups()) if m else None


def git(*args, timeout=5):
    out = subprocess.run(["git", "-C", str(EXTENSION), *args], capture_output=True, text=True, timeout=timeout)
    if out.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} : {out.stderr.strip()}")
    return out.stdout


def verifier(installee, aujourd_hui):
    """Interroge le dépôt d'origine et renvoie le contenu du cache."""
    erreur = None
    try:
        git("fetch", "--tags", "--quiet", timeout=8)
    except Exception as exc:  # réseau ou identifiants : on reste silencieux
        erreur = str(exc)
    versions = [t for t in (version_tuple(l) for l in git("tag", "-l", "v*").splitlines()) if t]
    disponible = ".".join(map(str, max(versions))) if versions and not erreur else None
    modifie = bool(git("status", "--porcelain").strip())
    return {"date": aujourd_hui, "installee": installee, "disponible": disponible,
            "extension": str(EXTENSION).replace("\\", "/"), "clone_modifie": modifie,
            **({"erreur": erreur} if erreur else {})}


def message(cache):
    lignes = []
    ext = cache["extension"]
    dispo, inst = version_tuple(cache.get("disponible")), version_tuple(cache.get("installee"))
    if dispo and inst and dispo > inst:
        lignes.append(f"Kit PAD {cache['installee']} installé, {cache['disponible']} disponible : `git pull` dans "
                      f"`{ext}`, puis relance Gemini. Voir « À faire » dans CHANGELOG.md.")
    if cache.get("clone_modifie"):
        lignes.append(f"Des fichiers du kit ont été modifiés dans `{ext}` : `git pull` risque un conflit. "
                      "`git status` pour voir lesquels.")
    return "\n".join(lignes)


def main():
    init_utf8()
    try:
        sys.stdin.read()  # entrée non utilisée
    except Exception:
        pass
    if not option_active("verification_version") or not (EXTENSION / ".git").exists():
        ok()
    try:
        installee = json.loads((EXTENSION / "gemini-extension.json").read_text(encoding="utf-8-sig"))["version"]
        aujourd_hui = datetime.date.today().isoformat()
        try:
            cache = json.loads(CACHE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            cache = {}
        if cache.get("date") != aujourd_hui or cache.get("installee") != installee:
            cache = verifier(installee, aujourd_hui)
            KIT_LOCAL.mkdir(parents=True, exist_ok=True)
            CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        texte = message(cache)
    except Exception as exc:
        log(f"verifier_version: vérification impossible ({exc})")
        ok()
    ok({"systemMessage": texte} if texte else None)


if __name__ == "__main__":
    main()
