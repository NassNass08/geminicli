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
│   ├── kit/options.md        options : cadrage automatique, contrôle des US, garde-fou
│   ├── skills/               cadrer-evolution, user-stories, traiter-revue-mr, diagnostiquer-erreur
│   ├── commands/             /livrer, /evaluer, /expliquer, /revue:repondre, /test:diagnostiquer,
│   │                         /resume:*, /cadrer, /cadrage:*, /us:*, /kit:options
│   ├── agents/               relecteur, verificateur-us (ils lisent le contexte du projet)
│   └── hooks/                fichiers et branches protégés, garde-fou de cadrage (optionnel)
├── projets/
│   ├── _modele/            squelette vide d'un profil + modèle de skill
│   └── <projet>/           un profil = un projet       → dans chaque repo du projet
│       ├── commun/           contexte.md, regles-metier.md, erreurs-connues.md → <repo>\.gemini\projet\
│       └── repos/<repo>/     GEMINI.md, .gemini\skills\, .gemini\protected-*.txt → <repo>\
├── specs-template/         dossier des User Stories (modèles, exemple) → <racine_specs> (section 11)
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
| `socle/kit/options.md` | Options par défaut (cadrage automatique, contrôle des US, garde-fou) | Importé par le GEMINI.md global ; `/kit:options` |
| Skill `cadrer-evolution` | Classer la demande, cadrer (léger ou complet, persisté), valider, coder par étapes | Auto (demande de fonctionnalité) ou `/cadrer` |
| Skill `user-stories` | Retrouver une US (`US-12`, `F03/US-12`, `F03`), lire feature et maquettes, contrôler les écarts | Auto (référence à une US) |
| Skill `traiter-revue-mr` | Traiter un commentaire de relecteur | Auto ou `/revue:repondre` |
| Skill `diagnostiquer-erreur` | Diagnostiquer une erreur, un test ou un build en échec | Auto ou `/test:diagnostiquer` |
| `/livrer` | Commits conventionnels + description de MR | Manuel |
| `/evaluer <fichier>` | Évaluer un fichier par rapport aux conventions du projet | Manuel |
| `/expliquer <cible>` | Explication pédagogique par blocs | Manuel |
| `/revue:repondre <commentaire>` | Analyse + correction + réponse au relecteur | Manuel |
| `/test:diagnostiquer <sortie>` | Diagnostic d'erreur | Manuel |
| `/resume:chef-projet [branche]` | Résumé non technique de la branche | Manuel |
| `/resume:tech-lead [branche]` | Résumé technique avec Mermaid | Manuel |
| `/cadrer <demande>` | Cadrage complet persisté, quelle que soit l'option | Manuel |
| `/cadrage:valider [cadrage]` | Valide le cadrage en cours et démarre l'étape 1 | Manuel |
| `/cadrage:statut [filtre]` | Cadrages en cours et validés, avec avancement | Manuel |
| `/us:nouvelle <Fxx> <texte>` | Crée une US au modèle depuis un texte collé (brouillon, après accord) | Manuel |
| `/us:lister [Fxx]` | Tableau des features et US (statut, âge de la copie) | Manuel |
| `/us:analyser <US>` | Analyse critique d'une US (sans cadrage ni code) | Manuel |
| `/us:verifier <US>` | Conformité des changements de la branche aux US (agent `verificateur-us`) | Manuel |
| `/kit:options [cadrage on\|off] [us on\|off] [garde-fou on\|off]` | Affiche ou modifie les options | Manuel |
| Subagent `relecteur` | Relecture exigeante, lecture seule, selon les règles du projet | « demande au relecteur de… » |
| Subagent `verificateur-us` | US ↔ code, règle par règle, écarts acceptés exclus | `/us:verifier` ou « vérifie l'US … » |
| Hook `kit-protect-files` | Bloque l'écriture des fichiers protégés (liste globale + `<repo>/.gemini/protected-files.txt`) et des migrations Alembic existantes | Avant `write_file` / `replace` |
| Hook `kit-guard-git-push` | Bloque push forcé sans lease, push vers une branche partagée (globale + `<repo>/.gemini/protected-branches.txt`), `--no-verify` | Avant `run_shell_command` |
| Hook `kit-gate-cadrage` (optionnel) | Bloque l'écriture hors du dossier des US tant qu'un cadrage est en cours sans validation | Avant `write_file` / `replace`, avec `--with-gate` |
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

Options : `--dry-run` partout ; `--with-lint` et `--with-gate` avec l'installation du socle ;
`--specs-root <chemin>` avec l'installation d'un projet (dossier des US, section 11). Si `python` n'existe pas :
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
2. `/skills list` : les 4 skills du socle (dont `user-stories`) + ceux du projet pour ce repo.
3. `/commands list` : 15 commandes.
4. `/tools` : les outils `read_file`, `glob`, `grep_search`, `list_directory`, `run_shell_command`
   doivent exister. Si un nom diffère dans ta version, corrige la ligne `tools:` de
   `.gemini\agents\relecteur.md` et `.gemini\agents\verificateur-us.md`.
5. `/hooks panel` : les hooks `kit-*` sont listés et actifs (sinon `/hooks enable <nom>`).
6. Demande de modifier un fichier listé dans `<repo>\.gemini\protected-files.txt` : refus « Fichier protégé ».
7. « demande au relecteur de relire mon dernier commit » : il cite les règles du projet.

## 7. Utilisation au quotidien

- **Nouvelle fonctionnalité** : décris-la (ou `/cadrer <demande>`) → réponds aux questions, valide le cadrage, Gemini code par étapes.
- **Nouvelle US** : `/us:nouvelle F03 <texte collé>`, puis `/us:analyser F03/US-12` pour la challenger.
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
- hooks actifs sans réglage supplémentaire (`/hooks panel`) ;
- `context.includeDirectories` pris en compte depuis `~/.gemini/settings.json` (sinon : section 11.7).

## 10. Passer en mode équipe

Le profil d'un projet a déjà la bonne forme : pour le partager, commite dans le repo ce que
l'installeur y dépose (`GEMINI.md`, `.gemini/projet/`, `.gemini/skills/`, `.gemini/protected-*.txt`)
après avoir retiré `/GEMINI.md` et `/.gemini/` de `.git/info/exclude`. Chacun garde son socle personnel
dans `~/.gemini` ; valide avec l'équipe les conventions de livraison avant de les mettre dans le projet.

Pour les User Stories : un dépôt dédié (`<projet>-specs`) pourrait partager le dossier des US et les
cadrages ; plus tard, un connecteur vers l'outil de spécification pourrait remplacer la saisie
manuelle (hors périmètre actuel).

## 11. US et cadrage

### 11.1 Le circuit

```
US locales (référence, saisies à la main depuis l'outil de spécification)
      │
      ▼
Cadrage métier + technique (challenge, écarts avec les US, plan) ──► fichier de cadrage persisté
      │  validation explicite du développeur
      ▼
Développement conforme au cadrage, étape par étape
      │
      ▼
Vérification de conformité (agent verificateur-us, /us:verifier) ──► /livrer
```

Chaque demande est classée : cadrage **complet** (nouvelle fonctionnalité, règle métier, écran ou
endpoint, migration, droits, back et front), **léger** (évolution limitée, 10 lignes, un « ok » suffit)
ou **aucun** (bug à cause claire, question, revue, livraison…). Aucun code n'est écrit avant la
validation du cadrage (« validé », « go », « ok pour le dev », ou `/cadrage:valider`).

### 11.2 Le dossier des US
- Installé par `install.py --projet …` dans `<parent commun des repos>\specs\` (ou `--specs-root`),
  **hors des repos** : jamais commité, sans toucher aux `.gitignore`. Une racine placée dans un repo
  est ajoutée à son `.git\info\exclude`.
- Contenu : `README.md` (mode d'emploi), `_modeles/` (feature, user-story, cadrage), `F00-exemple/`
  (fictive, `obsolète`). Un fichier existant n'est **jamais** écrasé, même à la réinstallation.
- Chaque repo reçoit `.gemini/projet/specs.md` (chemin de la racine), importé par son `GEMINI.md`
  (ligne `@./.gemini/projet/specs.md` à ajouter en tête d'un profil créé avant cette version).
- La racine et `~/.gemini/kit/` sont ajoutés à `context.includeDirectories` de `~/.gemini/settings.json`
  pour que Gemini puisse les lire et y écrire.
- Statuts : `validée` fait foi, `brouillon` = avertissement, `obsolète` = ignorée. Gemini ne modifie
  jamais une US ni son statut sans ton accord.

### 11.3 Saisir et référencer une US
- `/us:nouvelle F03 <texte collé>` : fichier au modèle, RG/CA numérotés, manques listés sans rien
  inventer, écrit en `brouillon` après accord. Complète `source`, `version_source`, `copie_le`,
  ajoute les maquettes dans `maquettes/`, puis passe en `validée`.
- Dans un prompt : `US-12`, `F03/US-12`, `F03`, ou `@<racine>/F03-…/US-12-….md`. Gemini lit aussi la
  `feature.md` et les maquettes (une maquette donne la forme ; le texte de l'US prévaut).

### 11.4 Options et surcharges
- Fichier `%USERPROFILE%\.gemini\kit\options.md` (conservé aux réinstallations) :
  `cadrage_automatique`, `controle_ecarts_us`, `garde_fou_cadrage` à `activé` / `désactivé`.
  Modifie-le avec `/kit:options …` ou à la main, puis `/memory reload`.
- Dans un prompt, pour la demande en cours : `#sans-cadrage`, `#sans-us`, `#cadrage` (force le complet).
  Toute étape sautée est annoncée en une ligne.

### 11.5 Garde-fou optionnel
`python install.py --with-gate` installe le hook `kit-gate-cadrage` et passe `garde_fou_cadrage` à
`activé`. Tant que `~/.gemini/kit/etat-cadrage.json` vaut `en_cadrage`, toute écriture hors du dossier
des US et de `~/.gemini/kit/` est bloquée. Gemini passe l'état à `validé` après ta validation, puis à
`aucun` en fin de travail. Pour le débloquer à la main : remets `{"statut": "aucun"}` dans le fichier.
Réinstaller sans `--with-gate` retire le hook et remet l'option à `désactivé`.

### 11.6 Limites
- Les règles de cadrage sont des **consignes** : le modèle peut les oublier. Seul le garde-fou bloque,
  et il ne protège pas d'une auto-validation par l'agent.
- Les US sont des **copies** : elles dérivent de la source. `copie_le` est rappelé dans chaque rapport
  d'écart ; au-delà de 30 jours, Gemini suggère de revérifier.
- Le dossier est **local** : ni partagé avec l'équipe, ni sauvegardé par Git. Sauvegarde-le toi-même.
- Gemini ne se souvient pas des conversations : la mémoire durable, ce sont les US et les cadrages.
  En complément : `gemini --resume` / `/resume` (reprise de session) et le mode plan en lecture seule
  (`/plan`, `--approval-mode=plan`), selon ta version.

### 11.7 Vérifications après installation
1. `python install.py --verifier --projet <p> --repo …` : racine des US, import et inclusion OK.
2. `/skills list` montre `user-stories` ; `/directory show` liste la racine des US.
3. `/us:lister` voit `F00-exemple` (US obsolètes).
4. Une demande de fonctionnalité déclenche un cadrage ; la même avec `#sans-cadrage` le saute.
Racine non lisible par Gemini : `/directory add <racine>` dans la session, ou lance
`gemini --include-directories <racine>`.

## 12. Traçabilité des règles US et cadrage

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
