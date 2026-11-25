# Kit Gemini CLI

Un kit qui fait travailler **Gemini CLI** comme un développeur rigoureux de ton équipe :

- il **cadre** chaque fonctionnalité avant de coder, et attend ta validation ;
- il **connaît ton projet** (métier, stack, conventions, fichiers à ne pas toucher) ;
- il **vérifie** son travail par rapport à tes User Stories, puis prépare commits et MR ;
- des **garde-fous** l'empêchent de modifier certains fichiers ou de pousser sur une branche partagée.

Aucun accès Internet, aucun droit administrateur : il suffit de **Gemini CLI** et de **Python 3**.

```
 Tu décris une demande
        │
        ▼
 Cadrage : Gemini lit le code et tes US, signale les écarts, propose un plan
        │   tu valides
        ▼
 Développement étape par étape
        │
        ▼
 Vérification de conformité aux US  ──►  commits et description de MR
```

**Sommaire**
1. [Installer en 10 minutes](#1-installer-en-10-minutes)
2. [Au quotidien : je veux… je fais…](#2-au-quotidien--je-veux-je-fais)
3. [Travailler avec les User Stories et le cadrage](#3-travailler-avec-les-user-stories-et-le-cadrage)
4. [Décrire un projet](#4-décrire-un-projet)
5. [Référence](#5-référence)
6. [Dépannage](#6-dépannage)
7. [Maintenance](#7-maintenance)
8. [Annexes](#8-annexes)

---

## 1. Installer en 10 minutes

**Prérequis** : `gemini --version` et `python --version` répondent (à défaut de `python` : `py` ou
`uv run python` dans toutes les commandes ci-dessous).

### Étape 1 — Récupérer le kit
Sur GitHub : **Code → Download ZIP**. Copie le ZIP sur ton poste, décompresse-le **hors de tes repos**
(ex. `C:\outils\gemini-kit`) et ouvre un terminal dans ce dossier.

### Étape 2 — Installer le socle (une fois par poste)
```
python install.py --dry-run
python install.py
```
Le socle va dans `%USERPROFILE%\.gemini\` : méthode de travail, skills, commandes, agents, garde-fous.
Ton `.gemini` existant est sauvegardé avant (`backup-<date>`).

### Étape 3 — Décrire ton projet (une fois par projet)
```
python install.py --nouveau-projet mon-projet
```
Puis, dans `projets\mon-projet\` :
1. renomme `repos\_repo` avec le nom de ton repo (un dossier par repo, ex. `mon-api`, `mon-front`) ;
2. remplis `commun\contexte.md`, `commun\regles-metier.md` et `repos\<repo>\GEMINI.md`.

Comment bien les remplir : [section 4](#4-décrire-un-projet).

### Étape 4 — Installer le projet dans ses repos
```
python install.py --projet mon-projet --repo mon-api=C:\dev\mon-projet\mon-api --repo mon-front=C:\dev\mon-projet\mon-front
```
- Le contexte du projet est copié dans chaque repo, et **exclu de Git localement** (rien dans `git status`).
- Un dossier des User Stories est créé à côté des repos : `C:\dev\mon-projet\specs\`
  (autre emplacement : `--specs-root <chemin>`).

### Étape 5 — Contrôler
```
python install.py --verifier --projet mon-projet --repo mon-api=C:\dev\mon-projet\mon-api --repo mon-front=C:\dev\mon-projet\mon-front
```
Doit finir par **« Aucun problème détecté. »**. Puis, dans `gemini` lancé depuis un repo du projet
(accepte la confiance du dossier si Gemini la demande) :

| Commande | Résultat attendu |
|---|---|
| `/memory show` | Le contexte global, puis celui du projet |
| `/skills list` | `cadrer-evolution`, `user-stories`, `traiter-revue-mr`, `diagnostiquer-erreur` (+ skills du projet) |
| `/commands list` | 15 commandes (`/cadrer`, `/us:lister`, `/livrer`…) |
| `/us:lister` | La feature d'exemple `F00` |
| `/tools` | `read_file`, `glob`, `grep_search`, `list_directory`, `run_shell_command` existent |
| `/hooks panel` | Les hooks `kit-*` sont actifs |

---

## 2. Au quotidien : je veux… je fais…

| Je veux… | Je fais… |
|---|---|
| Développer une fonctionnalité | Je la décris normalement. Gemini cadre, pose ses questions, attend « validé » |
| Forcer un cadrage complet | `/cadrer <demande>` ou `#cadrage` dans le message |
| Une petite correction sans cadrage | J'ajoute `#sans-cadrage` dans le message |
| Valider un cadrage | « validé », « go », « ok pour le dev », ou `/cadrage:valider` |
| Reprendre un cadrage (autre repo, autre jour) | `/cadrage:statut` |
| Ajouter une User Story | `/us:nouvelle F03 <texte collé>` |
| Voir mes User Stories | `/us:lister` (ou `/us:lister F03`) |
| Challenger une User Story | `/us:analyser F03/US-12` |
| Vérifier que mon code respecte les US | `/us:verifier F03/US-12` |
| Faire relire mon code | « demande au relecteur de relire mes changements » |
| Comprendre une erreur ou un test qui échoue | `/test:diagnostiquer <sortie collée>` |
| Répondre à un commentaire de MR | `/revue:repondre <commentaire collé>` |
| Préparer commits et MR | `git add …` puis `/livrer` |
| Comprendre un fichier ou un concept | `/expliquer <chemin ou sujet>` |
| Résumer ma branche | `/resume:chef-projet` ou `/resume:tech-lead` |
| Évaluer un fichier par rapport aux conventions | `/evaluer <chemin>` |
| Changer les options (cadrage, contrôle des US…) | `/kit:options` |

**Bon réflexe** : si Gemini se trompe deux fois de la même façon, ajoute la règle dans le contexte du
projet (section 4) plutôt que de la répéter dans chaque message.

---

## 3. Travailler avec les User Stories et le cadrage

### 3.1 Le dossier des User Stories
Il est créé **hors des repos** (`<dossier des repos>\specs\`), donc jamais commité, et partagé par le
back et le front.

```
specs\
├── README.md                      mode d'emploi
├── _modeles\                      feature.md, user-story.md, cadrage.md
├── F03-gestion-commandes\
│   ├── feature.md                 objectif, liste des US, règles transverses
│   ├── US-12-annuler-commande.md
│   ├── maquettes\US-12-detail.png
│   └── cadrages\2026-11-25-annulation.md
└── _hors-feature\cadrages\
```

Une US contient : un en-tête (statut, source, date de copie, maquettes), des **règles de gestion**
`RG-01…` et des **critères d'acceptation** `CA-01…` en Gherkin. Le statut décide de son poids :

| Statut | Effet |
|---|---|
| `validée` | Fait foi : tout écart avec ta demande est signalé avant de coder |
| `brouillon` | Simple contexte : un écart donne un avertissement |
| `obsolète` | Ignorée |

Gemini ne modifie **jamais** une US ni son statut sans ton accord : c'est toi qui passes une US en `validée`.

### 3.2 Ajouter une User Story
1. Copie le texte de l'US depuis l'outil de spécification.
2. `/us:nouvelle F03 <texte collé>` : Gemini met le texte au modèle, numérote règles et critères,
   **liste ce qui manque ou est ambigu sans rien inventer**, puis écrit le fichier après ton accord
   (statut `brouillon`).
3. Ajoute les maquettes dans `maquettes\`, complète `source` et `copie_le`, passe le statut à `validée`.

### 3.3 Citer une User Story dans un message
`US-12`, `F03/US-12`, `F03` (toute la feature), ou `@<chemin du fichier>`.
Exemple : « Implémente F03/US-12 côté back ». Gemini lit aussi la feature et les maquettes.
Une maquette donne **la forme** (disposition, libellés) ; si elle contredit le texte, **le texte gagne**.

### 3.4 Comment se passe un cadrage
Gemini classe chaque demande :

| Niveau | Quand | Ce que fait Gemini |
|---|---|---|
| **Complet** | Nouvelle fonctionnalité, règle métier, écran, endpoint, migration, droits, back + front | Écrit un fichier de cadrage dans `<feature>\cadrages\`, pose ses questions, attend ta validation |
| **Léger** | Petite évolution d'un existant, un seul repo | 10 lignes (compréhension, fichiers, écarts, questions) ; un « ok » suffit |
| **Aucun** | Bug à cause claire, question, revue, livraison, texte | Agit directement |

Pendant le cadrage, il compare ta demande aux US et te montre les **écarts** :

| Règle | Ce que dit l'US | Ce que tu demandes | Écart | Options |
|---|---|---|---|---|
| F03/US-12 RG-02 | annulation sous 24 h | annulation sous 48 h | contradiction | a / b / c |

Pour chaque écart, tu choisis : **(a)** suivre l'US, **(b)** suivre ta demande et consigner l'écart
comme accepté, **(c)** demander au métier (Gemini rédige la question).

Après ta validation, Gemini code **étape par étape** selon le plan. S'il découvre un imprévu, il
s'arrête et te propose d'amender le cadrage. À la fin : `/us:verifier`, puis `/livrer`.

Deux repos (back et front) : le même cadrage sert aux deux. Dans chaque repo, Gemini ne fait que les
étapes de ce repo ; dans l'autre, `/cadrage:statut` permet de reprendre.

Les cadrages sont la **mémoire du projet** : Gemini ne se souvient pas des conversations, mais il relit
les cadrages de la feature avant d'en ouvrir un nouveau.

### 3.5 Options
Fichier `%USERPROFILE%\.gemini\kit\options.md` (conservé quand tu réinstalles) :

| Option | Par défaut | Effet |
|---|---|---|
| `cadrage_automatique` | activé | Cadre dès que tu décris une fonctionnalité |
| `controle_ecarts_us` | activé | Compare chaque demande aux US concernées |
| `garde_fou_cadrage` | désactivé | Voir 3.6 |

Change-les avec `/kit:options cadrage off` (ou `us on|off`, `garde-fou on|off`), ou à la main, puis
`/memory reload`. Pour **un seul message** : `#sans-cadrage`, `#sans-us`, `#cadrage`.

### 3.6 Garde-fou (optionnel)
Les règles de cadrage sont des consignes : le modèle peut les oublier. Pour un vrai blocage :
```
python install.py --with-gate
```
Tant qu'un cadrage est ouvert sans validation, Gemini ne peut écrire que dans le dossier des US.
Débloquer à la main : mets `{"statut": "aucun"}` dans `%USERPROFILE%\.gemini\kit\etat-cadrage.json`.
Réinstaller sans `--with-gate` retire le garde-fou.

### 3.7 Limites à connaître
- Les US sont des **copies** : elles peuvent dériver de la source. Gemini rappelle la date de copie et
  suggère de revérifier au-delà de 30 jours.
- Le dossier des US est **local** : il n'est ni partagé avec l'équipe ni sauvegardé par Git.
  Sauvegarde-le toi-même.
- Le garde-fou n'empêche pas Gemini de se déclarer lui-même « validé » : relis ce qu'il fait.

---

## 4. Décrire un projet

Gemini ne sait de ton projet que ce qu'il lit : le code (quand il ouvre des fichiers) et les fichiers
de contexte (à chaque message). **Écris ce que le code ne dit pas** : ce qu'un nouveau développeur
compétent mettrait trois semaines à découvrir.

### 4.1 Les fichiers à remplir

| Fichier (dans `projets\<projet>\`) | Contient | Taille max |
|---|---|---|
| `commun\contexte.md` | Le produit en bref, les repos, la branche cible, les conventions, les fichiers à ne pas toucher, les pièges fréquents | 60 lignes |
| `commun\regles-metier.md` | Concepts métier, règles de gestion, statuts, droits par rôle, codes d'erreur, glossaire | 150 lignes |
| `commun\erreurs-connues.md` | Erreurs récurrentes : message exact → cause → solution | libre |
| `repos\<repo>\GEMINI.md` | Stack, commandes exactes (lancer, tester, lint, build), dossiers clés, règles techniques essentielles, skills du repo | 60 lignes |
| `repos\<repo>\.gemini\protected-files.txt` | Fichiers que Gemini ne doit pas modifier sans accord (un motif par ligne, ex. `**/tests/conftest.py`) | — |
| `repos\<repo>\.gemini\protected-branches.txt` | Branches partagées en plus de `main`, `master`, `develop` | — |
| `repos\<repo>\.gemini\skills\<nom>\SKILL.md` | Un savoir-faire répétitif et détaillé (patron de code, procédure) | 120 lignes |

Les contextes sont envoyés à **chaque** message : reste court. Le détail va dans un skill ou dans
`erreurs-connues.md`.

### 4.2 Écrire une bonne règle
Une règle est **impérative, précise et vérifiable**, avec sa raison si elle n'est pas évidente.

| À éviter | À écrire |
|---|---|
| « Faire attention aux droits. » | « Contrôle la lecture AVANT l'état : sinon un utilisateur hors périmètre reçoit 409 au lieu de 403 et apprend que la donnée existe. » |
| « Ne pas casser l'existant. » | « Ne modifie pas `services_partages.py` (autre équipe) : ajoute une méthode ou un paramètre optionnel. » |
| « Écrire du code propre. » | (à supprimer : trop vague pour changer quoi que ce soit) |
| « Les tests sont dans tests/. » | (à supprimer : le code le montre) |

Pour une règle métier, donne les **valeurs exactes** (seuils, codes, statuts, libellés).

**Ne jamais écrire** : ce que le code montre déjà, la documentation du framework, des secrets, des
données clients réelles, des noms de personnes (écris « le relecteur »), deux versions différentes
d'une même règle.

### 4.3 Les questions à te poser
- **Produit** : à quoi sert-il, pour qui ? Quels sont les 3 à 5 concepts centraux ? Quels mots ont un
  sens particulier ici ?
- **Règles** : quelles règles ne se voient pas dans une seule fonction (unicité, statuts, calculs) ?
  Qui a le droit de faire quoi ? Quels codes d'erreur le front attend-il ?
- **Organisation** : quels repos, qui possède quoi, quels fichiers ne pas toucher, quelle branche cible ?
- **Technique** : commandes exactes ? Meilleur fichier exemple à imiter ? Ce qui est déprécié ?
- **Pièges** : quelles erreurs reviennent ? Que casse un nouveau la première semaine ?

### 4.4 Créer un skill de projet
Copie `projets\_modele\modele-skill\` dans `repos\<repo>\.gemini\skills\<nom>\`. Le champ `name` doit
être égal au nom du dossier. La **description** est le seul texte que Gemini lit pour décider
d'utiliser le skill : décris la tâche et liste les mots déclencheurs (« route », « endpoint »,
« API »…).

### 4.5 Tester ton contexte
Dans un repo : `/memory reload`, puis pose trois questions dont tu connais la réponse (« qui peut
supprimer un X ? », « quelle commande lance les tests ? »). Les réponses doivent venir de ton contexte.

### 4.6 Modifier le contexte depuis un repo
Tu peux aussi éditer directement dans le repo (`GEMINI.md`, `.gemini\projet\`, `.gemini\skills\`),
puis sauvegarder le tout dans le kit :
```
python install.py --recuperer --projet mon-projet --repo mon-api=C:\dev\mon-projet\mon-api
```

---

## 5. Référence

### 5.1 Commandes Gemini

| Commande | Rôle |
|---|---|
| `/cadrer <demande>` | Cadrage complet, quelle que soit l'option |
| `/cadrage:valider [cadrage]` | Valide le cadrage en cours et démarre l'étape 1 |
| `/cadrage:statut [filtre]` | Cadrages en cours ou validés, avec leur avancement |
| `/us:nouvelle <Fxx> <texte>` | Crée une US au modèle (brouillon, après accord) |
| `/us:lister [Fxx]` | Tableau des features et US |
| `/us:analyser <US>` | Analyse critique d'une US, sans code |
| `/us:verifier <US>` | Conformité des changements de la branche aux US |
| `/kit:options […]` | Affiche ou modifie les options |
| `/livrer` | Commits conventionnels + description de MR |
| `/revue:repondre <commentaire>` | Analyse, correction et réponse à un relecteur |
| `/test:diagnostiquer <sortie>` | Diagnostic d'une erreur |
| `/evaluer <fichier>` | Évaluation par rapport aux conventions du projet |
| `/expliquer <cible>` | Explication pédagogique, par blocs |
| `/resume:chef-projet [branche]` | Résumé non technique de la branche |
| `/resume:tech-lead [branche]` | Résumé technique avec diagrammes |

### 5.2 Skills, agents et garde-fous

| Élément | Rôle |
|---|---|
| Skill `cadrer-evolution` | Classer la demande, cadrer, valider, coder par étapes |
| Skill `user-stories` | Retrouver une US, lire feature et maquettes, contrôler les écarts |
| Skill `traiter-revue-mr` | Traiter un commentaire de relecteur |
| Skill `diagnostiquer-erreur` | Diagnostiquer une erreur, un test ou un build |
| Agent `relecteur` | Relecture exigeante, en lecture seule, selon les règles du projet |
| Agent `verificateur-us` | Code ↔ US, règle par règle, écarts acceptés exclus |
| Hook `kit-protect-files` | Bloque l'écriture des fichiers protégés et des migrations Alembic existantes |
| Hook `kit-guard-git-push` | Bloque le push forcé, le push vers une branche partagée et `--no-verify` |
| Hook `kit-gate-cadrage` (`--with-gate`) | Bloque le code pendant un cadrage non validé |
| Hook `kit-lint-python` (`--with-lint`) | Lance `ruff` après l'écriture d'un fichier Python |

### 5.3 Options de `install.py`

| Commande | Effet |
|---|---|
| `python install.py [--with-gate] [--with-lint]` | Installe ou met à jour le socle |
| `python install.py --nouveau-projet <nom>` | Crée `projets\<nom>\` depuis le modèle |
| `python install.py --projet <p> --repo <nom>=<chemin> … [--specs-root <chemin>]` | Installe un projet dans ses repos et crée le dossier des US |
| `python install.py --recuperer --projet <p> --repo <nom>=<chemin>` | Copie le contexte d'un repo dans le kit |
| `python install.py --verifier [--projet <p> --repo …]` | Contrôle l'installation (fichiers, imports, hooks) |
| `python install.py --desinstaller [--projet <p> --repo …]` | Retire le projet, ou le socle |
| `--dry-run` (avec n'importe laquelle) | Montre ce qui serait fait, sans rien écrire |

L'installation est relançable. Un fichier de repo modifié à la main est sauvegardé (`.bak-<date>`)
avant d'être remplacé ; une US ou un cadrage existant n'est jamais écrasé.

### 5.4 Ce que contient le kit et où ça s'installe

```
gemini-kit\
├── install.py
├── socle\              → %USERPROFILE%\.gemini\        (une fois par poste)
│   ├── GEMINI.md          méthode de travail, chargée à chaque message
│   ├── kit\options.md     options
│   └── skills\  commands\  agents\  hooks\
├── projets\
│   ├── _modele\        squelette d'un projet + modèle de skill
│   └── <projet>\
│       ├── commun\     → <repo>\.gemini\projet\         (dans chaque repo du projet)
│       └── repos\<r>\  → racine du repo <r>
├── specs-template\     → <dossier des repos>\specs\     (jamais écrasé)
└── settings\           blocs de hooks fusionnés dans settings.json
```

Quand tu lances `gemini` dans un repo, il charge le socle, puis le `GEMINI.md` du repo, qui importe le
contexte, les règles métier et l'emplacement des US du projet.

---

## 6. Dépannage

| Symptôme | Solution |
|---|---|
| `python` n'est pas reconnu | Utilise `py install.py …` ou `uv run python install.py …` |
| `python` ouvre le Microsoft Store | Paramètres → Applications → Alias d'exécution : désactive « python.exe », ou utilise `py` |
| « settings.json n'est pas du JSON valide » | Corrige la ligne indiquée (commentaire, virgule en trop), puis relance ; le fichier n'a pas été modifié |
| « n'est pas la racine d'un repo Git » | Donne le dossier qui contient `.git`, pas un sous-dossier |
| `--verifier` : un hook renvoie « code 1 » ou « 9009 » | Dans `.gemini\settings.json`, corrige le début des lignes `"command"` (`python`, `py -3` ou chemin de `python.exe`) |
| `--verifier` : « importe @./.gemini/projet/specs.md » KO | Ajoute cette ligne en tête du `GEMINI.md` du repo (profil créé avant cette version) |
| Le contexte n'apparaît pas dans `/memory show` | Lance `gemini` depuis le repo, puis `/memory reload` |
| Skills du projet absents de `/skills list` | Accepte la confiance du dossier quand Gemini la demande, puis `/skills reload` |
| Gemini ne trouve pas les US | `/directory add <dossier des US>`, ou lance `gemini --include-directories <dossier des US>` |
| Un agent échoue sur un outil inconnu | Compare avec `/tools` et corrige la ligne `tools:` dans `.gemini\agents\*.md` |
| Un hook bloque une action légitime | `/hooks disable <nom>` le temps de l'action, ou ajuste la liste `protected-*.txt` |
| Gemini est bloqué par le garde-fou | Valide le cadrage, ou remets `{"statut": "aucun"}` dans `.gemini\kit\etat-cadrage.json` |

---

## 7. Maintenance

- **Mettre à jour le kit** : remplace le dossier, relance `python install.py`, puis l'installation de
  chaque projet. Tes options et tes US sont conservées.
- **Modifier une règle du socle** : édite `socle\…`, relance `python install.py`.
- **Modifier le contexte d'un projet** : édite `projets\<p>\` et réinstalle le projet, ou édite dans le
  repo puis `--recuperer`. Avec plusieurs repos, `commun\` est copié dans chacun : réinstalle-les tous.
- **Protéger un fichier ou une branche** : ajoute une ligne dans `<repo>\.gemini\protected-files.txt`
  ou `protected-branches.txt` (ce projet), ou dans `%USERPROFILE%\.gemini\hooks\` (tous les projets).
  Ces listes sont elles-mêmes protégées : seul toi peux les modifier.
- **Désinstaller un projet** : `python install.py --desinstaller --projet <p> --repo …`. Tes ajouts dans
  le repo et le dossier des US sont conservés.
- **Désinstaller le socle** : `python install.py --desinstaller`. Tes autres réglages et les
  sauvegardes `backup-*` sont conservés.

**Partager avec l'équipe** : commite dans chaque repo ce que l'installeur y dépose (`GEMINI.md`,
`.gemini\projet\`, `.gemini\skills\`, `.gemini\protected-*.txt`) après avoir retiré `/GEMINI.md` et
`/.gemini/` de `.git\info\exclude`. Chacun garde son socle personnel. Les US pourraient vivre dans un
dépôt dédié (`<projet>-specs`) ; un connecteur vers l'outil de spécification pourrait plus tard
remplacer la saisie manuelle.

---

## 8. Annexes

### 8.1 Installation manuelle (si aucun script ne peut tourner)

| Source | Destination |
|---|---|
| contenu de `socle\` | `%USERPROFILE%\.gemini\` |
| bloc `hooks` de `settings\hooks.json` | à fusionner dans `%USERPROFILE%\.gemini\settings.json`, en remplaçant `{{PYTHON}}` par `python` et `{{GEMINI_HOME}}` par ton dossier `.gemini` écrit avec des `/` |
| `projets\<p>\commun\*` | `<repo>\.gemini\projet\` (dans chaque repo) |
| `projets\<p>\repos\<r>\*` (dont `.gemini\`) | racine du repo `<r>` |
| `specs-template\*` | `<dossier des repos>\specs\` |
| — | crée `<repo>\.gemini\projet\specs.md` contenant `- racine_specs: <chemin des specs>` |
| — | dans `settings.json`, ajoute le dossier des specs et `<.gemini>/kit` à `context.includeDirectories` |
| — | ajoute `/GEMINI.md` et `/.gemini/` à `<repo>\.git\info\exclude` |

### 8.2 Points à confirmer selon ta version de Gemini CLI
- Les noms d'outils des agents (`/tools`).
- L'import `@./.gemini/projet/...` depuis le `GEMINI.md` d'un repo (`/memory show`).
- La prise en compte des skills d'un repo (`.gemini/skills/`) dans un dossier approuvé.
- La lecture de `context.includeDirectories` depuis `~/.gemini/settings.json` (sinon `/directory add`).
- La lecture des maquettes (images) par `read_file`.
- En complément possible : reprise de session (`gemini --resume`, `/resume`) et mode plan en lecture
  seule (`/plan`, `--approval-mode=plan`).

### 8.3 Traçabilité des règles User Stories et cadrage

| Règle | Contenu | Fichier(s) |
|---|---|---|
| US1 | Le dossier des US est la référence commune back/front, hors Git | specs-template/README.md, install.py, user-stories |
| US2 | Résoudre `US-xx`, `Fxx/US-xx`, `Fxx`, `@chemin` ; demander si ambigu | socle/GEMINI.md, user-stories, verificateur-us |
| US3 | Seules les US `validée` font foi ; `brouillon` = avertissement ; `obsolète` ignorée | user-stories, verificateur-us, specs-template/README.md |
| US4 | Lire la feature parente et les maquettes ; maquette = forme, texte prévaut | user-stories, verificateur-us, specs-template/README.md |
| US5 | Contrôle des écarts avant de coder : tableau et trois options | socle/GEMINI.md, user-stories, cadrer-evolution, cadrer.toml |
| US6 | Ne jamais modifier une US ni son statut sans accord | user-stories, us/nouvelle.toml, specs-template/README.md |
| US7 | Signaler l'âge de la copie (`copie_le`) dans tout rapport d'écart | user-stories, verificateur-us, us/lister.toml |
| CAD1 | Classer chaque demande : complet / léger / aucun | socle/GEMINI.md, cadrer-evolution |
| CAD2 | Cadrage complet persisté au modèle imposé | cadrer-evolution, cadrer.toml, specs-template/_modeles/cadrage.md |
| CAD3 | Lire les cadrages existants de la feature avant d'en ouvrir un | cadrer-evolution, relecteur |
| CAD4 | Pas de code avant validation explicite du cadrage entier | socle/GEMINI.md, cadrer-evolution, cadrage/valider.toml, gate_cadrage.py |
| CAD5 | Coder étape par étape ; s'arrêter sur tout écart au cadrage | socle/GEMINI.md, cadrer-evolution, cadrage/valider.toml |
| CAD6 | Statut du cadrage : en_cours → validé → réalisé / abandonné | cadrer-evolution, cadrage/valider.toml, cadrage/statut.toml |
| CAD7 | Un cadrage multi-repos ne réalise que les étapes du repo courant | cadrer-evolution, cadrage/valider.toml, cadrage/statut.toml |
| OPT1 | Respecter `options.md` et les surcharges ; annoncer toute étape sautée | socle/GEMINI.md, socle/kit/options.md, kit/options.toml, cadrer-evolution, user-stories |
