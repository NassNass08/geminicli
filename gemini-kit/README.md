# Kit Gemini CLI — socle réutilisable et profils projet

Ce kit donne à **Gemini CLI** une méthode de travail commune à tous tes projets (cadrage, revue,
diagnostic, livraison, Git), et un **profil par projet** qui lui apprend le métier, la stack et les
conventions de chaque projet. Tu décris chaque projet toi-même, en suivant les standards de la
[section 4](#4-standards-pour-bien-décrire-un-projet) et le modèle `projets/_modele/`.

Le kit est **autonome** : il ne demande ni accès Internet, ni droits administrateur, ni autre outil
que **Python 3** et **Gemini CLI**. Tout se fait avec `install.py`.

## 1. Le principe : deux couches

```
gemini-kit/
├── socle/                  général, installé une fois  → %USERPROFILE%\.gemini\
│   ├── GEMINI.md             ta méthode, ton style, tes conventions de livraison et Git
│   ├── skills/               cadrer-evolution, traiter-revue-mr, diagnostiquer-erreur
│   ├── commands/             /livrer, /evaluer, /expliquer, /revue:repondre, /us:analyser,
│   │                         /test:diagnostiquer, /resume:chef-projet, /resume:tech-lead
│   ├── agents/               relecteur, verificateur-us (ils lisent le contexte du projet)
│   └── hooks/                fichiers et branches protégés (listes globales + listes du repo)
├── projets/
│   ├── _modele/            squelette vide d'un profil + modèle de skill
│   └── <projet>/           un profil = un projet       → dans chaque repo du projet
│       ├── commun/           contexte.md, regles-metier.md, erreurs-connues.md → <repo>\.gemini\projet\
│       └── repos/<repo>/     GEMINI.md, .gemini\skills\, .gemini\protected-*.txt → <repo>\
├── settings/               blocs de hooks fusionnés dans settings.json
└── install.py
```

Quand tu lances `gemini` dans un repo, il charge : le `GEMINI.md` global (le socle), puis le
`GEMINI.md` du repo qui **importe** le contexte et les règles métier du projet. Les skills du socle sont
toujours disponibles ; ceux du projet seulement dans ses repos. Le contexte du projet prime sur le socle.

Tout ce qui est installé dans un repo est exclu de Git localement (`.git\info\exclude`) : rien
n'apparaît dans `git status`, rien n'est commité.

## 2. Ce que contient le kit

| Élément | Rôle | Déclenchement |
|---|---|---|
| `socle/GEMINI.md` | Méthode, vérification, format des réponses, livraison, Git | Chargé à chaque prompt |
| Skill `cadrer-evolution` | Cadrer une US / évolution avant de coder | Auto ou `/us:analyser` |
| Skill `traiter-revue-mr` | Traiter un commentaire de relecteur | Auto ou `/revue:repondre` |
| Skill `diagnostiquer-erreur` | Diagnostiquer une erreur, un test ou un build en échec | Auto ou `/test:diagnostiquer` |
| `/livrer` | Commits conventionnels + description de MR | Manuel |
| `/evaluer <fichier>` | Évaluer un fichier par rapport aux conventions du projet | Manuel |
| `/expliquer <cible>` | Explication pédagogique par blocs | Manuel |
| `/revue:repondre <commentaire>` | Analyse + correction + réponse au relecteur | Manuel |
| `/us:analyser <US ou chemin>` | Cadrage sans code | Manuel |
| `/test:diagnostiquer <sortie>` | Diagnostic d'erreur | Manuel |
| `/resume:chef-projet [branche]` | Résumé non technique de la branche | Manuel |
| `/resume:tech-lead [branche]` | Résumé technique avec Mermaid | Manuel |
| Subagent `relecteur` | Relecture exigeante, lecture seule, selon les règles du projet | « demande au relecteur de… » |
| Subagent `verificateur-us` | US ↔ code, règle par règle | « vérifie l'US … » |
| Hook `kit-protect-files` | Bloque l'écriture des fichiers protégés (liste globale + `<repo>/.gemini/protected-files.txt`) et des migrations Alembic existantes | Avant `write_file` / `replace` |
| Hook `kit-guard-git-push` | Bloque push forcé sans lease, push vers une branche partagée (globale + `<repo>/.gemini/protected-branches.txt`), `--no-verify` | Avant `run_shell_command` |
| Hook `kit-lint-python` (optionnel) | `ruff check` après écriture d'un `.py` | Après `write_file` / `replace`, avec `--with-lint` |
| `projets/_modele/` | Squelette d'un profil projet et modèle de skill | `install.py --nouveau-projet` |

## 3. Installation

### Prérequis
- Gemini CLI installé (`gemini --version`) et Python 3.8+ (`python`, `py` ou `uv run python`).
- Aucun droit administrateur : tout est écrit dans ton profil et dans tes repos.

### Étapes
1. Récupère le kit (sur GitHub : **Code → Download ZIP**), copie le ZIP sur le poste (clé, partage, mail),
   décompresse-le **hors** des repos
   (ex. `C:\outils\gemini-kit`), ouvre un terminal dans ce dossier.
2. **Socle** (une fois par poste, et à chaque mise à jour du kit) :
   ```
   python install.py --dry-run
   python install.py
   ```
3. **Projet** (une fois par projet décrit dans `projets/`, voir section 5 ; `nom` = dossier
   `projets/<projet>/repos/<nom>`) :
   ```
   python install.py --projet mon-projet --repo mon-api=C:\chemin\mon-api --repo mon-front=C:\chemin\mon-front
   ```
4. **Contrôle** (doit finir par « Aucun problème détecté. ») :
   ```
   python install.py --verifier --projet mon-projet --repo mon-api=C:\chemin\mon-api --repo mon-front=C:\chemin\mon-front
   ```
   Il vérifie les fichiers, les imports du `GEMINI.md` de chaque repo, et lance réellement les hooks.

Options : `--dry-run` partout ; `--with-lint` avec l'installation du socle. Si `python` n'existe pas :
`py` ou `uv run python`. Toute installation est relançable ; un fichier de repo modifié à la main est
sauvegardé en `<fichier>.bak-<date>` avant d'être remplacé.

### Installation manuelle (si aucun script ne peut être lancé)

| Source | Destination |
|---|---|
| contenu de `socle\` | `%USERPROFILE%\.gemini\` |
| bloc `hooks` de `settings\hooks.json` | à fusionner dans `%USERPROFILE%\.gemini\settings.json`, en remplaçant `{{PYTHON}}` par `python` (ou `py -3`) et `{{GEMINI_HOME}}` par ton dossier `.gemini` écrit avec des `/` (ex. `C:/Users/<toi>/.gemini`) |
| `projets\<p>\commun\*` | `<repo>\.gemini\projet\` (dans chaque repo du projet) |
| `projets\<p>\repos\<r>\*` (dont `.gemini\`) | racine du repo `<r>` |
| — | ajoute `/GEMINI.md` et `/.gemini/` à `<repo>\.git\info\exclude` |

## 4. Standards pour bien décrire un projet

### 4.1 Le principe

Gemini ne sait rien de ton projet en dehors de ce qu'il lit. Il lit deux choses :
- **le code**, quand il ouvre des fichiers : inutile de le lui répéter ;
- **les fichiers de contexte**, à chaque message : c'est là qu'il apprend **ce que le code ne dit pas**.

Règle d'or : **écris ce qu'un nouveau développeur compétent mettrait trois semaines à découvrir.**
Le vocabulaire métier, les règles qui ne se voient pas dans une seule fonction, les décisions et leur
raison, les frontières (ce qu'on ne touche pas), les commandes exactes, les pièges.

### 4.2 Où va quoi

| Niveau | Fichier (dans le kit) | Installé dans | Chargé | Contenu |
|---|---|---|---|---|
| Toi | `socle/GEMINI.md` | `~/.gemini/GEMINI.md` | Toujours | Ta méthode, ton style, tes conventions de livraison |
| Projet | `projets/<p>/commun/contexte.md` | `<repo>/.gemini/projet/` | À chaque message (importé) | Le projet en bref, repos, branches, conventions communes, fichiers protégés, pièges |
| Métier | `projets/<p>/commun/regles-metier.md` | `<repo>/.gemini/projet/` | À chaque message (importé) | Vocabulaire, règles de gestion, droits, statuts |
| Erreurs | `projets/<p>/commun/erreurs-connues.md` | `<repo>/.gemini/projet/` | À la demande (diagnostic) | Symptôme → cause → solution |
| Repo | `projets/<p>/repos/<r>/GEMINI.md` | `<repo>/GEMINI.md` | Dans ce repo | Stack, commandes, arborescence, règles techniques essentielles, imports |
| Savoir-faire | `projets/<p>/repos/<r>/.gemini/skills/<s>/` | `<repo>/.gemini/skills/` | Quand la tâche correspond | Procédures détaillées, patrons de code, grilles |
| Garde-fous | `projets/<p>/repos/<r>/.gemini/protected-*.txt` | `<repo>/.gemini/` | Par les hooks | Fichiers et branches protégés |

Choisir : **une règle utile à presque chaque tâche** → contexte ou GEMINI.md du repo (court).
**Un savoir-faire utile pour un type de tâche** → skill (détaillé). **Une info de dépannage** → erreurs connues.

### 4.3 Budgets de longueur

Ce qui est chargé à chaque message coûte à chaque message et dilue l'attention du modèle.

| Fichier | Budget |
|---|---|
| `contexte.md` | 60 lignes |
| `regles-metier.md` | 150 lignes |
| `GEMINI.md` d'un repo | 60 lignes |
| Corps d'un `SKILL.md` | 60 à 120 lignes |
| Fichier de `references/` d'un skill | 200 lignes |

Au-delà : déplace le détail dans un skill ou dans `erreurs-connues.md`.

### 4.4 Écrire une bonne règle

Une bonne règle est **impérative, précise, vérifiable**, avec la **raison** si elle n'est pas évidente.

| Mauvais | Bon |
|---|---|
| « Faire attention aux droits. » | « Appelle le contrôle de lecture AVANT tout contrôle d'état : sinon un utilisateur hors périmètre reçoit 409 au lieu de 403 et apprend que la donnée existe. » |
| « Les pourcentages sont particuliers. » | « Pourcentages stockés en décimal (0,75), affichés en % (75). Conversion une seule fois, dans le store, jamais dans le template. » |
| « Ne pas casser l'existant. » | « Ne modifie pas `services_partages.py` (autre équipe) : ajoute une méthode ou un paramètre nommé optionnel. » |
| « Écrire du code propre. » | (à supprimer : trop vague pour changer un comportement) |
| « Les tests sont dans tests/. » | (à supprimer si le code le montre ; garder seulement ce qui surprend : « les fixtures partagées sont dans `tests/conftest.py`, non modifiable ») |

Ajoute un exemple court (faire / ne pas faire) quand la règle porte sur du code.
Pour une règle métier, donne des **valeurs concrètes** (codes, statuts, libellés exacts).

### 4.5 Ce qu'il ne faut PAS écrire

- Ce que le code montre déjà : liste exhaustive des fichiers, copie de classes, documentation du framework.
- Des règles vagues ou des vœux pieux (« être rigoureux », « optimiser »).
- Des secrets : mots de passe, jetons, URLs internes avec identifiants, données clients réelles.
- Des noms de personnes : écris « le relecteur », « l'équipe X ».
- Des règles contradictoires entre deux fichiers : une règle a un seul endroit de référence ; ailleurs,
  un renvoi ou une version condensée qui dit la même chose.

### 4.6 Contenu de chaque fichier

#### `contexte.md` (le projet en 60 lignes)
1. **En bref** : ce que fait le produit, pour qui, en 2-3 lignes ; modules principaux.
2. **Repos** : nom, rôle, stack en une ligne chacun ; comment ils communiquent.
3. **Branches** : branche cible des MR, branches partagées, convention de nommage si spécifique.
4. **Conventions communes** : fins de ligne, langue du code et des commits, politique de tests,
   outil de suivi, environnement (OS, terminal).
5. **Fichiers à ne pas modifier sans accord** : avec la raison (autre équipe, transverse, généré).
6. **Pièges fréquents** : 5 à 10 erreurs que Gemini (ou un nouveau) commettrait, une ligne chacune.

#### `regles-metier.md` (le métier en 150 lignes)
- Phrase d'en-tête : « En cas de contradiction avec le code, le code fait foi : signale l'écart. »
- **Généralités** : concepts centraux et leurs relations (un X contient des Y…), unités et formats.
- **Par module** : règles de gestion numérotées si possible, statuts (id et libellé), transitions
  autorisées, droits par rôle (un tableau rôle × action si c'est complexe), messages et codes d'erreur
  exacts, unicité, calculs.
- **Glossaire** : chaque terme métier ou sigle, une ligne.

#### `erreurs-connues.md`
Une entrée par erreur récurrente : **symptôme** (message exact), **cause**, **piste**, **exemple**.
Ajoute une entrée chaque fois qu'une erreur fait perdre plus de 15 minutes.

#### `GEMINI.md` d'un repo (60 lignes)
1. Les lignes d'import du contexte projet (déjà dans le modèle).
2. **Stack et commandes exactes** : installer, lancer, tester (une commande ciblée), lint, build, migrations.
3. **Arborescence connue** : 3 à 6 lignes sur les dossiers clés, et « explore avant de supposer ».
4. **Ne pas modifier sans accord** : spécifique au repo.
5. **Règles essentielles** : les 6 à 10 règles techniques qui évitent les plus gros dégâts.
6. **Skills du repo** : « pour une route → skill X ; pour un test → skill Y ».

#### Un skill de projet
Crée un skill quand un savoir-faire revient souvent et dépasse ~30 lignes (patron de store, création
d'une route, écriture de tests, migrations…). Structure du `SKILL.md` :
- en-tête YAML : `name` (= nom du dossier, minuscules et tirets) et `description` ;
- **Quand l'utiliser** → **Procédure** (étapes numérotées) → **Règles** → **Pièges connus** →
  **Ce qu'il faut rendre** → **Fichiers de référence** (et quand les lire).

La **description** est le seul texte que Gemini voit pour décider d'activer le skill : décris la tâche
et liste les mots déclencheurs en français et en anglais (« route », « endpoint », « API »…). Deux
skills ne doivent pas se disputer les mêmes mots. Modèle : `projets/_modele/modele-skill/SKILL.md`.

#### `protected-files.txt` / `protected-branches.txt`
Un motif glob par ligne (`**/tests/conftest.py`) / une branche par ligne (`develop`). Les hooks
bloquent alors l'écriture ou le push et Gemini doit demander ton accord.

### 4.7 Les questions à se poser

**Produit** : À quoi sert le produit, pour qui ? Quels sont les 3-5 concepts métier centraux et leurs
relations ? Quels mots ont un sens particulier ici ?
**Règles** : Quelles règles ne se voient pas dans une seule fonction (unicité, statuts, transitions,
calculs, conversions) ? Qui a le droit de faire quoi, selon quel statut ? Quels messages ou codes
d'erreur le front attend-il ?
**Organisation** : Quels repos, qui possède quoi ? Quels fichiers ne pas toucher et pourquoi ? Quelle
branche cible ? Comment livrer (format de commit, de MR, dépendances entre repos) ?
**Technique** : Commandes exactes pour lancer, tester, linter, migrer ? Patrons de code à imiter (le
meilleur fichier exemple) ? Ce qui est déprécié ou en cours de migration (ancien / nouveau style) ?
**Pièges** : Quelles erreurs reviennent ? Qu'est-ce qu'un nouveau casse la première semaine ?
**Limites** : Qu'est-ce qu'on ne fait pas (pas de tests front, pas de nouvelle dépendance…) ?

### 4.8 Tester le contexte

Dans le repo, lance `gemini`, puis :
1. `/memory show` : le contexte et les règles métier apparaissent.
2. Pose trois questions dont tu connais la réponse (« qui peut supprimer un X ? », « quelle commande
   lance les tests du module Y ? », « que se passe-t-il si Z ? ») : les réponses doivent venir du contexte.
3. Demande une petite évolution : Gemini doit cadrer, citer les bonnes règles et respecter les fichiers
   protégés.

### 4.9 Faire vivre le contexte
- Gemini se trompe deux fois de la même façon → ajoute ou précise une règle, au bon niveau.
- Une règle n'a jamais servi depuis des mois → supprime-la.
- Le code a changé → le code fait foi ; corrige le contexte.
- Après une modification faite dans un repo, sauvegarde-la dans le kit avec `--recuperer` (section 5).

## 5. Ajouter un nouveau projet

1. **Crée le profil** :
   ```
   python install.py --nouveau-projet mon-projet
   ```
   Cela copie `projets/_modele/` dans `projets/mon-projet/`. Pour partir d'un projet proche (même
   stack), copie plutôt son dossier et adapte-le.
2. **Renomme** `projets/mon-projet/repos/_repo` avec le nom de ton repo (un dossier par repo).
3. **Remplis**, en suivant la section 4 : `commun/contexte.md`, `commun/regles-metier.md`,
   `commun/erreurs-connues.md`, `repos/<repo>/GEMINI.md`, et si besoin les listes
   `repos/<repo>/.gemini/protected-*.txt` et des skills (`projets/_modele/modele-skill/`).
4. **Installe et contrôle** :
   ```
   python install.py --projet mon-projet --repo <repo>=C:\chemin\repo
   python install.py --verifier --projet mon-projet --repo <repo>=C:\chemin\repo
   ```
5. **Teste** dans Gemini (section 4.8).

Tu peux aussi écrire directement dans le repo (`GEMINI.md`, `.gemini/projet/`, `.gemini/skills/`) puis
sauvegarder le tout dans le kit, ce qui crée ou met à jour le profil :
```
python install.py --recuperer --projet mon-projet --repo <repo>=C:\chemin\repo
```

## 6. Vérifications dans Gemini CLI

Lance `gemini` depuis un repo du projet (accepte la confiance du dossier si Gemini la demande), puis :

1. `/memory show` : le socle, puis le `GEMINI.md` du repo avec le contexte et les règles métier importés.
2. `/skills list` : les 3 skills du socle + ceux du projet pour ce repo.
3. `/commands list` : 8 commandes.
4. `/tools` : les outils `read_file`, `glob`, `grep_search`, `list_directory`, `run_shell_command`
   doivent exister. Si un nom diffère dans ta version, corrige la ligne `tools:` de
   `.gemini\agents\relecteur.md` et `.gemini\agents\verificateur-us.md`.
5. `/hooks panel` : les hooks `kit-*` sont listés et actifs (sinon `/hooks enable <nom>`).
6. Demande de modifier un fichier listé dans `<repo>\.gemini\protected-files.txt` : refus « Fichier protégé ».
7. « demande au relecteur de relire mon dernier commit » : il cite les règles du projet.

## 7. Utilisation au quotidien

- **Nouvelle US** : `/us:analyser <texte de l'US ou chemin>` → réponds aux questions, valide le plan, puis demande le code.
- **Retour de revue** : `/revue:repondre <commentaire collé>`.
- **Test qui échoue** : `/test:diagnostiquer <sortie de tests ou de build>`.
- **Fin de dev** : « demande au relecteur de relire mes changements », puis `git add` et `/livrer`.
- **Comprendre un fichier** : `/expliquer <chemin>`.
- **Point avec le chef de projet** : `/resume:chef-projet` (ou `/resume:tech-lead`).

## 8. Dépannage

| Symptôme | Cause probable | Solution |
|---|---|---|
| `python` n'est pas reconnu | Python pas dans le PATH | `py install.py ...` ou `uv run python install.py ...` |
| `python` ouvre le Microsoft Store | Alias Windows | Paramètres → Applications → Alias d'exécution : désactiver « python.exe » ; ou utiliser `py` |
| « settings.json n'est pas du JSON valide » | Commentaire ou virgule en trop dans `settings.json` | Corriger le fichier (le message donne la ligne), relancer. L'installeur n'y a pas touché |
| « n'est pas la racine d'un repo Git » | Chemin vers un sous-dossier | Donner le dossier qui contient `.git` |
| `--verifier` : hook « code 1 » ou « code 9009 » | Commande Python des hooks invalide | Ouvrir `.gemini\settings.json`, corriger le début des lignes `"command"` (`python`, `py -3` ou chemin complet de `python.exe`) |
| Les règles n'apparaissent pas dans `/memory show` | Gemini lancé hors du repo, profil pas installé, ou contexte pas rechargé | Lancer `gemini` depuis le repo ; `install.py --verifier --projet ...` ; `/memory reload` |
| Skills du projet absents de `/skills list` | Dossier du repo non approuvé (« trusted folder ») | Accepter la confiance du dossier quand Gemini la demande, puis `/skills reload` |
| Skill ou commande absent | Pas rechargé | `/skills reload`, `/commands reload`, ou relancer `gemini` |
| Un subagent échoue sur un outil inconnu | Nom d'outil différent dans ta version | Voir `/tools`, corriger `tools:` dans `.gemini\agents\*.md` |
| Un hook bloque une action légitime | Motif trop large | Voir section 9 |
| Accents illisibles dans les messages des hooks | Ancienne version des hooks | Relancer l'installeur |

## 9. Maintenance

- **Modifier une règle du socle** : édite `socle/…` dans le kit, relance `python install.py`.
- **Modifier le contexte d'un projet** : édite dans le repo (effet immédiat après `/memory reload`),
  puis `python install.py --recuperer --projet <p> --repo <r>=<chemin>` ; ou édite `projets/<p>/` et
  relance l'installation du projet. Pour un projet à plusieurs repos, `commun/` est copié dans chacun :
  modifie-le dans le kit puis réinstalle tous les repos.
- **Protéger un fichier** : ajoute un motif glob dans `<repo>\.gemini\protected-files.txt` (ce projet)
  ou `%USERPROFILE%\.gemini\hooks\protected-files.txt` (tous les projets). Idem pour les branches avec
  `protected-branches.txt`. Ces listes sont elles-mêmes protégées : seul toi peux les modifier.
- **Désactiver un hook ponctuellement** : `/hooks disable kit-protect-files` (puis `/hooks enable …`).
- **Mettre à jour le kit** : remplace le dossier, relance le socle puis chaque projet.
- **Désinstaller un projet** : `python install.py --desinstaller --projet <p> --repo <r>=<chemin>`
  (retire seulement les fichiers du kit ; ce que tu as ajouté dans le repo reste).
- **Désinstaller le socle** : `python install.py --desinstaller` (tes autres réglages et les
  sauvegardes `backup-*` sont conservés).

### Points à confirmer au premier lancement
Le kit suit la documentation de Gemini CLI ; ces points peuvent varier selon ta version :
- noms des outils des subagents (`/tools`, voir section 6) ;
- import `@./.gemini/projet/...` depuis le `GEMINI.md` du repo (vérifier avec `/memory show`) ;
- skills de workspace (`<repo>/.gemini/skills/`) pris en compte dans un dossier approuvé ;
- hooks actifs sans réglage supplémentaire (`/hooks panel`).

## 10. Passer en mode équipe

Le profil d'un projet a déjà la bonne forme : pour le partager, commite dans le repo ce que
l'installeur y dépose (`GEMINI.md`, `.gemini/projet/`, `.gemini/skills/`, `.gemini/protected-*.txt`)
après avoir retiré `/GEMINI.md` et `/.gemini/` de `.git/info/exclude`. Chacun garde son socle personnel
dans `~/.gemini` ; valide avec l'équipe les conventions de livraison avant de les mettre dans le projet.
