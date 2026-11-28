# Journal des versions du Kit PAD

Versionnage sémantique (`version` de `gemini-extension.json`, tags `vX.Y.Z`) :
- **MAJEUR** : une action manuelle est nécessaire dans les données locales ou dans le projet ;
- **MINEUR** : nouvelle commande, skill, règle ou option, sans action ;
- **CORRECTIF** : correction sans changement de comportement attendu.

Chaque version a une rubrique **« À faire à la mise à jour »**, obligatoire. Rien à faire :
« Rien : `git pull` puis relancer Gemini. »

## [1.0.0] - 2026-11-25
### À faire à la mise à jour
- Première installation : suivre « Installer sur mon poste » du README.
- Depuis l'ancienne installation (`install.py`) : suivre « Migrer depuis l'ancienne installation » du
  README (suppression des anciens fichiers, puis clone).
### Ajouté
- Le dépôt est l'extension Gemini CLI de l'équipe PAD (`kit-pad`, « Kit PAD ») : installation par `git clone` dans
  `%USERPROFILE%\.gemini\extensions\kit-pad`, mise à jour par `git pull`.
- Skills `standards-front` (règles F-01 à F-60) et `standards-back` (règles B-01 à B-51), activés avant
  tout travail sur du code ; ligne « Standards techniques » dans le `GEMINI.md` de chaque repo.
- Commandes `/pad:version` et `/pad:verifier` (contrôle de l'installation en lecture seule).
- Hook `pad-verifier-version` (SessionStart) : signale une nouvelle version ou un clone modifié, au plus
  une fois par jour.
- Options `lint_python` et `verification_version` ; listes protégées personnelles dans
  `%USERPROFILE%\.gemini\pad\protected-files.txt` et `protected-branches.txt`.
- `modeles/` : données locales, projet, dossier des US, skill de projet (fichiers `.modele` jamais chargés).
- `MAINTENANCE.md`, `RECETTE.md`, ce journal.
### Modifié
- Hooks déclarés dans l'extension (`hooks/hooks.json`) ; les hooks optionnels (garde-fou, lint) sont
  toujours déclarés et lisent leur option à chaque appel.
- Fichiers protégés et branches partagées : fusion de la liste du kit, de la liste personnelle et de
  celle du repo. Le clone du kit (`**/.gemini/extensions/**`) est protégé.
- Garde-fou : la racine des US autorisée est lue dans `.gemini/projet/specs.md` du repo courant.
- `/evaluer`, l'agent `relecteur` et `cadrer-evolution` s'appuient sur les standards et citent leurs
  identifiants.
- `/pad:options` gère les nouvelles options ; plus aucune réinstallation nécessaire.
### Supprimé
- `install.py` et `settings/` : remplacés par l'installation manuelle par clone Git.
- `socle/`, `projets/`, `specs-template/` : contenus déplacés dans l'extension et dans `modeles/`.
