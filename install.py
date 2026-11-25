"""Installeur du kit Gemini CLI — Python 3.8+ seul, sans dépendance ni accès réseau.

Le kit a deux couches :
  socle/            méthode générale (contexte global, skills, commandes, subagents, hooks) → ~/.gemini
  projets/<p>/      un profil par projet → dans chaque repo du projet
      commun/         contexte.md, regles-metier.md, erreurs-connues.md → <repo>/.gemini/projet/
      repos/<r>/      GEMINI.md, .gemini/skills/, .gemini/protected-*.txt → <repo>/
  specs-template/   dossier des User Stories → <racine_specs> (hors des repos, jamais écrasé)

Exemples (depuis le dossier du kit) :
  python install.py [--with-gate] [--with-lint]       installe ou met à jour le socle
  python install.py --projet mon-projet --repo mon-api=C:\\dev\\mon-api --repo mon-front=C:\\dev\\mon-front
                    [--specs-root C:\\dev\\specs]   (défaut : <parent commun des repos>/specs)
  python install.py --nouveau-projet monprojet        crée projets/monprojet/ depuis le modèle
  python install.py --recuperer --projet monprojet --repo mon-api=C:\\dev\\mon-api
                                                      copie le contexte d'un repo dans le kit
  python install.py --verifier [--projet ... --repo ...]
  python install.py --desinstaller [--projet ... --repo ...]
  Ajouter --dry-run pour simuler. Sans "python" : "py install.py ..." ou "uv run python install.py ...".
"""
import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
SOCLE = KIT / "socle"
PROJETS = KIT / "projets"
MODELE = PROJETS / "_modele"
SPECS_TEMPLATE = KIT / "specs-template"
HOOK_BLOCKS = {"base": KIT / "settings" / "hooks.json",
               "lint": KIT / "settings" / "hooks-lint-optionnel.json",
               "gate": KIT / "settings" / "hooks-gate-optionnel.json"}
BACKUP_ITEMS = ["GEMINI.md", "settings.json", "skills", "commands", "agents", "hooks", "kit"]
DOSSIER_PROJET = Path(".gemini") / "projet"  # où va commun/ dans chaque repo
SPECS_MD = DOSSIER_PROJET / "specs.md"  # généré par repo : chemin local de la racine des US
NE_PAS_ECRASER = {Path("kit") / "options.md"}  # réglages de l'utilisateur

DRY = False
STAMP = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
problemes = []


def dire(msg):
    print(("[SIMULATION] " if DRY else "") + msg)


def gemini_home():
    return Path.home() / ".gemini"


def fichiers(racine):
    if not racine.is_dir():
        return []
    return sorted(p.relative_to(racine) for p in racine.rglob("*")
                  if p.is_file() and "__pycache__" not in p.parts and ".bak-" not in p.name)


def copier(src, dest, sauvegarder=False):
    if sauvegarder and dest.exists() and dest.read_bytes() != src.read_bytes():
        dire(f"Sauvegarde de {dest} en {dest.name}.bak-{STAMP}")
        if not DRY:
            shutil.copy2(dest, dest.with_name(f"{dest.name}.bak-{STAMP}"))
    dire(f"Copie vers {dest}")
    if not DRY:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)


def supprimer(chemins, plafond):
    """Supprime des fichiers puis les dossiers devenus vides, sans remonter au-dessus de `plafond`."""
    dossiers = set()
    for f in chemins:
        if f.exists():
            dire(f"Suppression de {f}")
            if not DRY:
                f.unlink()
        dossiers.update(p for p in f.parents if plafond in p.parents)
    for d in sorted(dossiers, key=lambda p: -len(p.parts)):
        if d.exists() and not any(d.iterdir()):
            dire(f"Suppression du dossier vide {d}")
            if not DRY:
                d.rmdir()


# ---------------------------------------------------------------- hooks / settings.json
def hook_names():
    blocks = [json.loads(p.read_text(encoding="utf-8")) for p in HOOK_BLOCKS.values()]
    return {h["name"] for b in blocks for groups in b["hooks"].values()
                           for g in groups for h in g["hooks"]}


def python_command():
    """Commande écrite dans settings.json pour lancer les hooks (vérifiée, pas devinée)."""
    for cmd in (["python"], ["py", "-3"], ["python3"]):
        if not shutil.which(cmd[0]):
            continue
        try:
            out = subprocess.run(cmd + ["--version"], capture_output=True, text=True, timeout=10)
        except (OSError, subprocess.SubprocessError):
            continue
        if out.returncode == 0 and "Python 3" in (out.stdout + out.stderr):
            return " ".join(cmd)
    exe = sys.executable.replace("\\", "/")
    print(f"Attention : ni 'python' ni 'py' dans le PATH ; les hooks utiliseront {exe}.")
    return f'"{exe}"' if " " in exe else exe


def lire_settings(path):
    if not path.exists() or not path.read_text(encoding="utf-8-sig").strip():
        return {}
    return json.loads(path.read_text(encoding="utf-8-sig"))  # ValueError si JSON invalide


def retirer_hooks_kit(settings):
    names = hook_names()
    hooks = settings.get("hooks")
    if not isinstance(hooks, dict):
        return
    for event in list(hooks):
        if not isinstance(hooks[event], list):
            continue
        kept = []
        for group in hooks[event]:
            group["hooks"] = [h for h in group.get("hooks", []) if h.get("name") not in names]
            if group["hooks"]:
                kept.append(group)
        if kept:
            hooks[event] = kept
        else:
            del hooks[event]
    if not hooks:
        del settings["hooks"]


def ajouter_hooks_kit(settings, blocs, python_cmd):
    home = slash(gemini_home())
    for path in (HOOK_BLOCKS[b] for b in blocs):
        text = path.read_text(encoding="utf-8").replace("{{GEMINI_HOME}}", home).replace("{{PYTHON}}", python_cmd)
        for event, groups in json.loads(text)["hooks"].items():
            settings.setdefault("hooks", {}).setdefault(event, []).extend(groups)


def slash(path):
    return str(path).replace("\\", "/")


def inclure_dossiers(settings, chemins, retirer=False):
    """Ajoute (ou retire) des dossiers de context.includeDirectories sans toucher aux autres."""
    contexte = settings.setdefault("context", {})
    actuels = contexte.get("includeDirectories", [])
    cles = {slash(c).lower().rstrip("/") for c in chemins}
    garder = [d for d in actuels if not (retirer and slash(d).lower().rstrip("/") in cles)]
    deja = {slash(d).lower().rstrip("/") for d in garder}
    ajouts = [] if retirer else [slash(c) for c in chemins if slash(c).lower().rstrip("/") not in deja]
    if ajouts:
        dire(f"Ajout aux répertoires inclus de Gemini : {', '.join(ajouts)}")
    contexte["includeDirectories"] = garder + ajouts
    if not contexte["includeDirectories"]:
        del contexte["includeDirectories"]
    if not contexte:
        del settings["context"]


def modifier_settings(fonction):
    """Lit settings.json, applique fonction(settings), réécrit ; JSON invalide → problème, rien écrit."""
    path = gemini_home() / "settings.json"
    try:
        settings = lire_settings(path)
    except ValueError as exc:
        problemes.append(f"{path} n'est pas du JSON valide ({exc}) : rien n'y a été écrit. "
                         "Corrige le fichier puis relance.")
        return
    fonction(settings)
    ecrire_json(path, settings)


def ecrire_texte(path, texte):
    dire(f"Écriture de {path}")
    if not DRY:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(texte, encoding="utf-8")


def ecrire_json(path, data):
    dire(f"Écriture de {path}")
    if not DRY:
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- socle
def installer_socle(args):
    gh = gemini_home()
    dire(f"Dossier Gemini : {gh}")
    existants = [i for i in BACKUP_ITEMS if (gh / i).exists()]
    if existants:
        backup, n = gh / f"backup-{STAMP}", 2
        while backup.exists():  # relance dans la même seconde
            backup, n = gh / f"backup-{STAMP}-{n}", n + 1
        dire(f"Sauvegarde de {', '.join(existants)} dans {backup}")
        if not DRY:
            backup.mkdir(parents=True)
            for item in existants:
                src = gh / item
                (shutil.copytree if src.is_dir() else shutil.copy2)(src, backup / item)

    for rel in fichiers(SOCLE):
        if rel in NE_PAS_ECRASER and (gh / rel).exists():
            dire(f"Conservé (tes réglages) : {rel.as_posix()}")
            continue
        copier(SOCLE / rel, gh / rel)

    # Option garde-fou alignée sur la présence du hook ; fichier d'état créé si absent.
    options = gh / "kit" / "options.md"
    texte = options.read_text(encoding="utf-8") if options.exists() else (SOCLE / "kit" / "options.md").read_text(encoding="utf-8")
    valeur = "activé" if args.with_gate else "désactivé"
    nouveau = "\n".join(f"- garde_fou_cadrage: {valeur}" if l.startswith("- garde_fou_cadrage:") else l
                        for l in texte.splitlines()) + "\n"
    if nouveau != texte:
        ecrire_texte(options, nouveau)
    etat = gh / "kit" / "etat-cadrage.json"
    if args.with_gate and not etat.exists():
        ecrire_texte(etat, '{"statut": "aucun"}\n')

    python_cmd = python_command()
    dire(f"Commande Python des hooks : {python_cmd}")
    blocs = ["base"] + (["lint"] if args.with_lint else []) + (["gate"] if args.with_gate else [])

    def appliquer(settings):
        retirer_hooks_kit(settings)
        ajouter_hooks_kit(settings, blocs, python_cmd)
        inclure_dossiers(settings, [gh / "kit"])  # options et état du cadrage modifiables par l'agent
    modifier_settings(appliquer)


def desinstaller_socle():
    gh = gemini_home()
    kit_dir = gh / "kit"
    racines = lire_racines()
    supprimer([gh / r for r in fichiers(SOCLE)] + [kit_dir / "etat-cadrage.json", kit_dir / "racines-specs.txt"], gh)
    if (gh / "settings.json").exists():
        modifier_settings(lambda s: (retirer_hooks_kit(s), inclure_dossiers(s, [kit_dir] + racines, retirer=True)))
    print("Les dossiers des US (racines des specs) ne sont jamais supprimés.")
    print("Les sauvegardes backup-* de .gemini sont conservées : restaure-les si besoin.")


# ---------------------------------------------------------------- projets
def lire_repos(args, doit_exister=True):
    """--repo nom=chemin → [(nom, Path)] ; contrôle que le profil et le repo existent."""
    projet = PROJETS / args.projet
    if doit_exister and not projet.is_dir():
        problemes.append(f"Profil projet introuvable : {projet}. Disponibles : {', '.join(profils()) or 'aucun'}.")
        return []
    resultat = []
    for spec in args.repo or []:
        nom, sep, chemin = spec.partition("=")
        if not sep or not nom or not chemin:
            problemes.append(f"--repo {spec} : format attendu nom=chemin (ex. mon-api=C:\\dev\\mon-api).")
            continue
        if doit_exister and not (projet / "repos" / nom).is_dir():
            connus = ", ".join(p.name for p in sorted((projet / "repos").iterdir()) if p.is_dir())
            problemes.append(f"--repo {nom} : pas de dossier repos/{nom} dans le profil {args.projet} (connus : {connus}).")
            continue
        repo = Path(chemin).expanduser().resolve()
        if not (repo / ".git").exists():
            problemes.append(f"{chemin} n'est pas la racine d'un repo Git (pas de dossier .git).")
            continue
        resultat.append((nom, repo))
    if not resultat and not problemes:
        problemes.append("Indique au moins un --repo nom=chemin.")
    return resultat


def profils():
    return [p.name for p in sorted(PROJETS.iterdir()) if p.is_dir() and not p.name.startswith("_")]


def correspondances(projet, nom, repo):
    """[(source dans le kit, destination dans le repo)] pour un repo d'un projet."""
    commun, specifique = projet / "commun", projet / "repos" / nom
    return ([(commun / r, repo / DOSSIER_PROJET / r) for r in fichiers(commun)]
            + [(specifique / r, repo / r) for r in fichiers(specifique)])


def chemin_exclude(repo):
    try:
        out = subprocess.run(["git", "-C", str(repo), "rev-parse", "--git-path", "info/exclude"],
                             capture_output=True, text=True, timeout=10)
        if out.returncode == 0 and out.stdout.strip():
            p = Path(out.stdout.strip())
            return p if p.is_absolute() else repo / p
    except (OSError, subprocess.SubprocessError):
        pass
    return repo / ".git" / "info" / "exclude"


def exclure(repo, entrees):
    exclude = chemin_exclude(repo)
    lignes = exclude.read_text(encoding="utf-8").splitlines() if exclude.exists() else []
    nouvelles = [e for e in entrees if e not in lignes]
    if nouvelles:
        dire(f"Exclusion locale de {', '.join(nouvelles)} dans {exclude}")
        if not DRY:
            exclude.parent.mkdir(parents=True, exist_ok=True)
            with exclude.open("a", encoding="utf-8") as f:
                f.write(("\n" if lignes and lignes[-1] else "") + "\n".join(nouvelles) + "\n")


def lire_racines():
    path = gemini_home() / "kit" / "racines-specs.txt"
    if not path.exists():
        return []
    return [Path(l.strip()) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def racine_par_defaut(repos):
    commun = Path(os.path.commonpath([str(r) for r in repos]))
    if commun in repos:  # un seul repo (ou repos imbriqués) : à côté, pas dedans
        commun = commun.parent
    return commun / "specs"


def repo_englobant(chemin):
    for p in [chemin, *chemin.parents]:
        if (p / ".git").exists():
            return p
    return None


def installer_specs(racine):
    """Crée la racine des US et y copie le modèle sans jamais écraser un fichier existant."""
    dire(f"Racine des US : {racine}")
    for rel in fichiers(SPECS_TEMPLATE):
        dest = racine / rel
        if dest.exists():
            continue  # tes US et modèles modifiés ne sont jamais écrasés
        copier(SPECS_TEMPLATE / rel, dest)
    englobant = repo_englobant(racine)
    if englobant:  # garde-fou : jamais commité
        dire(f"La racine des US est dans le repo {englobant} : exclusion locale.")
        exclure(englobant, ["/" + racine.relative_to(englobant).as_posix() + "/"])
    racines = lire_racines()
    if not any(slash(r).lower() == slash(racine).lower() for r in racines):
        ecrire_texte(gemini_home() / "kit" / "racines-specs.txt",
                     "".join(slash(r) + "\n" for r in racines + [racine]))
    modifier_settings(lambda s: inclure_dossiers(s, [racine]))


def installer_projet(args):
    projet = PROJETS / args.projet
    repos = lire_repos(args)
    if not repos:
        return
    racine = Path(args.specs_root).expanduser().resolve() if args.specs_root else racine_par_defaut([r for _, r in repos])
    installer_specs(racine)
    for nom, repo in repos:
        dire(f"--- {args.projet} / {nom} → {repo}")
        paires = correspondances(projet, nom, repo)
        for src, dest in paires:
            copier(src, dest, sauvegarder=True)
        ecrire_texte(repo / SPECS_MD, f"""# User Stories du projet (fichier généré par l'installeur)
- racine_specs: {slash(racine)}
- Mode d'emploi : {slash(racine)}/README.md ; modèles : {slash(racine)}/_modeles/
""")
        racines = sorted({d.relative_to(repo).parts[0] + ("/" if len(d.relative_to(repo).parts) > 1 else "")
                          for _, d in paires} | {".gemini/"})
        exclure(repo, ["/" + r for r in racines])


def desinstaller_projet(args):
    projet = PROJETS / args.projet
    for nom, repo in lire_repos(args):
        supprimer([dest for _, dest in correspondances(projet, nom, repo)] + [repo / SPECS_MD], repo)
    print("Le dossier des US est conservé (il contient tes US et tes cadrages).")


def recuperer_projet(args):
    """Repo → kit : sauvegarde le contexte d'un repo dans projets/<p>/ (crée le profil si besoin)."""
    projet = PROJETS / args.projet
    for nom, repo in lire_repos(args, doit_exister=False):
        dire(f"--- {nom} ({repo}) → {projet}")
        paires = []
        if (repo / "GEMINI.md").exists():
            paires.append((repo / "GEMINI.md", projet / "repos" / nom / "GEMINI.md"))
        for rel in fichiers(repo / ".gemini"):
            src = repo / ".gemini" / rel
            if rel == Path("projet") / "specs.md":
                continue  # propre à ce poste : régénéré à l'installation
            if rel.parts[0] == "projet":
                paires.append((src, projet / "commun" / Path(*rel.parts[1:])))
            elif rel.name != "settings.json":
                paires.append((src, projet / "repos" / nom / ".gemini" / rel))
        if not paires:
            problemes.append(f"Rien à récupérer dans {repo} (ni GEMINI.md ni .gemini/).")
        for src, dest in paires:
            copier(src, dest)


def nouveau_projet(nom):
    dest = PROJETS / nom
    if dest.exists():
        problemes.append(f"{dest} existe déjà.")
        return
    dire(f"Création de {dest} depuis le modèle")
    if not DRY:
        shutil.copytree(MODELE, dest)
    print(f"""Étapes suivantes :
  1. Renomme {dest / 'repos' / '_repo'} avec le nom de ton repo (un dossier par repo).
  2. Remplis commun/contexte.md, commun/regles-metier.md et repos/<repo>/GEMINI.md
     en suivant les standards du README (section 4).
  3. python install.py --projet {nom} --repo <repo>=<chemin>""")


# ---------------------------------------------------------------- vérification
def lancer_hook(command, payload, cwd=None):
    out = subprocess.run(command, input=json.dumps(payload), shell=True, capture_output=True,
                         text=True, encoding="utf-8", timeout=30, cwd=cwd)
    return out.returncode, out.stderr.strip()


def controle(ok, message):
    print(f"  {'OK ' if ok else 'KO '} {message}")
    if not ok:
        problemes.append(message)


def verifier(args):
    gh = gemini_home()
    manquants = [r for r in fichiers(SOCLE) if not (gh / r).exists()]
    controle(not manquants, f"Socle dans {gh} : {len(fichiers(SOCLE)) - len(manquants)}/{len(fichiers(SOCLE))} fichiers")
    try:
        settings = lire_settings(gh / "settings.json")
    except ValueError as exc:
        controle(False, f"settings.json illisible : {exc}")
        settings = {}
    commandes = {h["name"]: h["command"] for groups in settings.get("hooks", {}).values()
                 for g in groups for h in g.get("hooks", []) if "name" in h}
    cas = {
        "kit-protect-files": [({"tool_name": "write_file", "tool_input": {"file_path": "x/.gemini/settings.json"}}, 2),
                                 ({"tool_name": "write_file", "tool_input": {"file_path": "src/a.py"}}, 0)],
        "kit-guard-git-push": [({"tool_name": "run_shell_command", "tool_input": {"command": "git push --force"}}, 2),
                                  ({"tool_name": "run_shell_command", "tool_input": {"command": "git status"}}, 0)],
    }
    inclus = {slash(d).lower().rstrip("/") for d in settings.get("context", {}).get("includeDirectories", [])}
    controle(slash(gh / "kit").lower() in inclus, f"{slash(gh / 'kit')} dans context.includeDirectories")
    if "kit-gate-cadrage" in commandes:
        controle((gh / "kit" / "etat-cadrage.json").exists(), "Garde-fou : fichier d'état présent")
    for name, tests in cas.items():
        if name not in commandes:
            controle(False, f"Hook {name} présent dans settings.json")
            continue
        for payload, attendu in tests:
            code, err = lancer_hook(commandes[name], payload)
            controle(code == attendu, f"Hook {name} : code {code} (attendu {attendu}) {err[:200] if code != attendu else ''}")

    if not args.projet:
        return
    projet = PROJETS / args.projet
    for nom, repo in lire_repos(args):
        paires = correspondances(projet, nom, repo)
        manquants = [d for _, d in paires if not d.exists()]
        controle(not manquants, f"{args.projet}/{nom} dans {repo} : {len(paires) - len(manquants)}/{len(paires)} fichiers")
        specs = repo / SPECS_MD
        controle(specs.exists(), f"{SPECS_MD.as_posix()} présent dans {repo}")
        if specs.exists():
            ligne = next((l for l in specs.read_text(encoding="utf-8").splitlines() if "racine_specs:" in l), "")
            racine = ligne.split("racine_specs:", 1)[-1].strip()
            controle(bool(racine) and Path(racine).is_dir(), f"Racine des US {racine} existe")
            controle(racine.lower().rstrip("/") in inclus, f"Racine des US {racine} dans context.includeDirectories")
        gemini_md = repo / "GEMINI.md"
        if gemini_md.exists():
            importe = "@./.gemini/projet/specs.md" in gemini_md.read_text(encoding="utf-8")
            controle(importe, f"{gemini_md} importe @./.gemini/projet/specs.md (ajoute cette ligne en tête)")
            for ligne in gemini_md.read_text(encoding="utf-8").splitlines():
                if ligne.startswith("@"):
                    cible = (repo / ligne[1:].strip()).resolve()
                    controle(cible.exists(), f"Import {ligne.strip()} de {gemini_md} résolu")
        liste = repo / ".gemini" / "protected-files.txt"
        if "kit-protect-files" in commandes and liste.exists():
            motifs = [l.strip() for l in liste.read_text(encoding="utf-8").splitlines()
                      if l.strip() and not l.startswith("#")]
            for motif in motifs:  # un fichier fictif qui correspond au motif doit être bloqué
                exemple = repo / motif.replace("**/", "x/").replace("*", "x")
                code, _ = lancer_hook(commandes["kit-protect-files"],
                                      {"tool_name": "write_file", "tool_input": {"file_path": str(exemple)}}, repo)
                controle(code == 2, f"Motif protégé {motif} de {nom} bloqué par le hook")


# ---------------------------------------------------------------- main
def main():
    global DRY
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    p = argparse.ArgumentParser(description="Installe le socle Gemini CLI et les profils projet.",
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("--projet", help="nom du profil dans projets/")
    p.add_argument("--repo", action="append", metavar="NOM=CHEMIN",
                   help="repo du projet (répétable) : nom du dossier repos/<nom> = chemin local du repo")
    p.add_argument("--with-lint", action="store_true", help="socle : ajoute le hook ruff (non bloquant)")
    p.add_argument("--with-gate", action="store_true",
                   help="socle : ajoute le garde-fou qui bloque le code pendant un cadrage non validé")
    p.add_argument("--specs-root", metavar="CHEMIN",
                   help="projet : dossier des User Stories (défaut : <parent commun des repos>/specs)")
    p.add_argument("--dry-run", action="store_true", help="affiche ce qui serait fait, n'écrit rien")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--verifier", action="store_true", help="contrôle le socle (et le projet si --projet)")
    mode.add_argument("--desinstaller", action="store_true", help="retire le projet (si --projet) ou le socle")
    mode.add_argument("--recuperer", action="store_true", help="copie le contexte des repos dans projets/<projet>/")
    mode.add_argument("--nouveau-projet", metavar="NOM", help="crée projets/NOM/ depuis le modèle")
    args = p.parse_args()
    DRY = args.dry_run

    if (args.recuperer or args.repo) and not args.projet:
        p.error("--repo et --recuperer demandent --projet")
    if args.projet and not args.repo:
        p.error("--projet demande au moins un --repo nom=chemin")

    if args.nouveau_projet:
        nouveau_projet(args.nouveau_projet)
    elif args.verifier:
        verifier(args)
    elif args.desinstaller:
        desinstaller_projet(args) if args.projet else desinstaller_socle()
    elif args.recuperer:
        recuperer_projet(args)
    elif args.projet:
        installer_projet(args)
    else:
        installer_socle(args)

    if problemes:
        print("\nProblèmes :")
        for pb in problemes:
            print(f"  - {pb}")
        sys.exit(1)
    print("\nAucun problème détecté.")


if __name__ == "__main__":
    main()
