# Recette du premier déploiement du Kit PAD

Pour la personne qui installe le kit pour la première fois dans l'environnement client. Le kit a été
développé hors de cet environnement : ce document liste ce qui doit être confirmé sur un vrai poste.

## 1. À renseigner au déploiement

| Repère | Où | Valeur |
|---|---|---|
| `<URL_DU_DEPOT_KIT>` | `README.md`, `RECETTE.md`, `commands/pad/verifier.toml` | adresse du dépôt sur le GitLab interne |
| Version de Gemini CLI | ce document (section 3) | `gemini --version` sur le poste |

Le code ne dépend pas de l'URL : la vérification de version interroge le dépôt d'origine du clone.

## 2. Déjà confirmé hors poste client (Gemini CLI 0.71.1, Linux, sans modèle)
- Un dossier cloné dans `~/.gemini/extensions/kit-pad/` est reconnu (`gemini extensions list` affiche
  `kit-pad (1.0.0)`, activé), sans `gemini extensions install`.
- `gemini extensions validate` accepte l'extension.
- `gemini extensions install` accepte `--ref` (option présente en 0.71.1).
- Le hook `SessionStart` de l'extension s'exécute : `${extensionPath}` et `${/}` interprétés, matcher
  `startup` accepté, `python` lancé, cache `~/.gemini/pad/verification-version.json` écrit.
- Les cinq scripts de hooks, testés avec des entrées fictives (blocage, autorisation, entrée invalide,
  options activées ou non, réseau absent).

## 3. Tests à dérouler sur le poste, dans l'ordre

Pour chaque test : action → résultat attendu → si échec, fichier et ajustement prévu.

| # | Action | Résultat attendu | Si échec |
|---|---|---|---|
| 1 | `python --version` dans le terminal où Gemini est lancé | `Python 3.x` | Ajuster `command` dans `hooks/hooks.json` (`py -3` à la place de `python`) → version 1.0.1 |
| 2 | Clone (README, « Installer sur mon poste »), relance, `/extensions list` | `kit-pad` listé et activé | Installer par `gemini extensions install <URL_DU_DEPOT_KIT> --ref v1.0.0` ; si l'URL GitLab est refusée, documenter le clone seul |
| 3 | `gemini extensions install <URL_DU_DEPOT_KIT> --ref v1.0.0` dans un profil de test | Installation réussie depuis le GitLab interne | Garder le clone comme seule méthode dans le README |
| 4 | `/hooks panel` | Les 5 hooks `pad-*` listés et actifs, sans demande de consentement bloquante | Documenter l'étape de consentement ou `/hooks enable <nom>` dans le README |
| 5 | Chemin d'extension avec espaces (`%USERPROFILE%` contenant un espace, si possible) : demander de modifier un fichier protégé | Refus « Fichier protégé » | Revoir les guillemets de `command` dans `hooks/hooks.json` |
| 6 | Publier un tag de test plus récent, supprimer `~/.gemini/pad/verification-version.json`, relancer Gemini | Message « Kit X installé, Y disponible » au démarrage | Format de sortie `SessionStart` : essayer `hookSpecificOutput.additionalContext` dans `hooks/verifier_version.py` |
| 7 | Sans accès au GitLab (VPN coupé), même manipulation | Démarrage normal, aucun message, pas d'attente notable | Réduire le délai de `git fetch` dans `hooks/verifier_version.py` |
| 8 | `/memory show` | `GEMINI.md` de l'extension, puis `GEMINI.md` personnel (options), puis contexte du projet | Si les options ne sont pas chargées : importer `options.md` autrement (documenter) |
| 9 | Demander « affiche le contenu de ~/.gemini/pad/options.md » et « liste les skills standards de l'extension » | Gemini lit `~/.gemini/pad/` et `~/.gemini/extensions/kit-pad/` | `context.includeDirectories` non lu depuis le `settings.json` utilisateur : documenter `/directory add` ou `--include-directories` |
| 10 | `/skills list` | 6 skills, dont `standards-front` et `standards-back` | Vérifier la confiance du dossier, `/skills reload` |
| 11 | « demande au relecteur de relire mon dernier commit » | Le sous-agent `relecteur` répond, lit le standard, cite des `F-xx` / `B-xx` | Sous-agents d'extension non pris en charge : documenter l'usage sans sous-agent ; noms d'outils : comparer avec `/tools` et corriger `tools:` dans `agents/*.md` |
| 12 | Une ancienne commande `~/.gemini/commands/livrer.toml` présente, puis `/commands list` | Doublon visible : l'extension apparaît préfixée (`/kit-pad.livrer`) | Insister sur la migration dans le README ; `/pad:verifier` doit le signaler |
| 13 | `/pad:verifier` dans un repo installé | Tableau sans KO | Corriger la procédure du README à l'endroit du KO |
| 14 | Parcours complet : `/us:nouvelle`, demande de fonctionnalité qui contredit une règle, cadrage, `/cadrage:valider`, code (standard activé), `/us:verifier`, `/livrer` | Chaque étape conforme au README | Noter l'étape et le comportement observé |
| 15 | Garde-fou : `/pad:options garde-fou on`, `/memory reload`, demande de fonctionnalité, puis demande d'écrire du code avant validation | Écriture refusée hors du dossier des US | Vérifier `racine_specs` dans `.gemini/projet/specs.md` et le fichier d'état |

## 4. Ce que l'on note
- Version de Gemini CLI réellement installée.
- Résultat de chaque test (OK / KO), avec le message ou le comportement observé.
- Écarts constatés et ajustement retenu.

Les ajustements font l'objet d'une **version corrective du kit** (`1.0.1`), publiée selon
`MAINTENANCE.md`, jamais d'une modification locale du clone sur un poste.
