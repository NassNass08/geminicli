# Kit PAD (`kit-pad`)

L'extension Gemini CLI de l'équipe de développement **PAD** : elle fait travailler **Gemini CLI** comme un développeur rigoureux de ton équipe :

- il **cadre** chaque fonctionnalité avant de coder, et attend ta validation ;
- il **connaît ton projet** (métier, stack, conventions, fichiers à ne pas toucher) ;
- il **applique des standards techniques** front (Angular) et back (FastAPI, SQLAlchemy, Alembic, pytest),
  dont il cite les règles (`F-22`, `B-29`) ;
- il **vérifie** son travail par rapport à tes User Stories, puis prépare commits et MR ;
- des **garde-fous** l'empêchent de modifier certains fichiers ou de pousser sur une branche partagée.

Installation par `git clone`, mise à jour par `git pull`. Aucun script d'installation, aucun droit
administrateur : il suffit de **Gemini CLI**, **Git** et **Python 3** (pour les garde-fous).

```
 Tu décris une demande
        │
        ▼
 Cadrage : Gemini lit le code et tes US, signale les écarts, propose un plan
        │   tu valides
        ▼
 Développement étape par étape, selon les standards techniques
        │
        ▼
 Vérification de conformité aux US  ──►  commits et description de MR
```

**Sommaire**
1. [Installer sur mon poste](#1-installer-sur-mon-poste)
2. [Installer dans un projet](#2-installer-dans-un-projet)
3. [Au quotidien](#3-au-quotidien)
4. [User Stories et cadrage](#4-user-stories-et-cadrage)
5. [Standards techniques front et back](#5-standards-techniques-front-et-back)
6. [Décrire un projet](#6-décrire-un-projet)
7. [Mettre à jour le kit](#7-mettre-à-jour-le-kit)
8. [Référence](#8-référence)
9. [Dépannage](#9-dépannage)
10. [Migrer depuis l'ancienne installation](#10-migrer-depuis-lancienne-installation)
11. [Annexes](#11-annexes)

Pour faire évoluer le kit : [MAINTENANCE.md](MAINTENANCE.md). Historique : [CHANGELOG.md](CHANGELOG.md).

---

## 1. Installer sur mon poste

Une seule fois par poste. Toutes les commandes se lancent dans **PowerShell**.

### 1.1 Prérequis
| Vérifier | Commande |
|---|---|
| Gemini CLI installé | `gemini --version` |
| Git installé, avec accès au GitLab interne | `git --version` |
| Python 3 dans le PATH (pour les hooks) | `python --version` |

Tu as déjà utilisé l'ancienne installation du kit (fichiers copiés dans `.gemini`) ? Commence par la
[section 10](#10-migrer-depuis-lancienne-installation).

### 1.2 Cloner l'extension
```powershell
git clone <URL_DU_DEPOT_KIT> "$env:USERPROFILE\.gemini\extensions\kit-pad"
```
Ce dossier est le **code du kit** : ne le modifie jamais à la main (sinon `git pull` entre en conflit).

> Alternative : `gemini extensions install <URL_DU_DEPOT_KIT> --ref v1.0.0`. Le clone reste la méthode
> recommandée : c'est lui que `git pull` et `/pad:version` savent mettre à jour.

### 1.3 Copier les données locales
Tes réglages personnels vivent hors du clone, dans `%USERPROFILE%\.gemini\pad\` : une mise à jour du kit
n'y touche jamais. Copie les modèles **sans écraser** ce qui existe déjà :
```powershell
robocopy "$env:USERPROFILE\.gemini\extensions\kit-pad\modeles\donnees-locales\pad" "$env:USERPROFILE\.gemini\pad" /E /XC /XN /XO
```
Puis ton fichier de contexte personnel `%USERPROFILE%\.gemini\GEMINI.md` :
- **il n'existe pas** : copie le modèle
  ```powershell
  Copy-Item "$env:USERPROFILE\.gemini\extensions\kit-pad\modeles\donnees-locales\GEMINI.md.modele" "$env:USERPROFILE\.gemini\GEMINI.md"
  ```
- **il existe déjà** : ne le remplace pas, **ajoute** simplement cette ligne à la fin :
  ```
  @./pad/options.md
  ```

### 1.4 Autoriser Gemini à lire le kit
Gemini ne lit que les dossiers de son espace de travail. Ouvre `%USERPROFILE%\.gemini\settings.json`
(crée-le s'il n'existe pas) et ajoute le bloc `context`, chemins absolus avec des `/` :
```json
{
  "context": {
    "includeDirectories": [
      "C:/Users/<TON_LOGIN>/.gemini/pad",
      "C:/Users/<TON_LOGIN>/.gemini/extensions/kit-pad"
    ]
  }
}
```
Si le fichier contient déjà d'autres réglages, ajoute seulement `context` (ou complète
`includeDirectories` s'il existe). Tu ajouteras plus tard le dossier des US de chaque projet (section 2).

### 1.5 Relancer et contrôler
Ferme et relance `gemini`, puis :

| Commande | Résultat attendu |
|---|---|
| `/extensions list` | `kit-pad (1.0.0)`, activée |
| `/skills list` | 6 skills : `cadrer-evolution`, `user-stories`, `traiter-revue-mr`, `diagnostiquer-erreur`, `standards-front`, `standards-back` |
| `/commands list` | 17 commandes (`/cadrer`, `/us:lister`, `/livrer`, `/pad:verifier`…) |
| `/hooks panel` | 5 hooks : `pad-protect-files`, `pad-gate-cadrage`, `pad-guard-git-push`, `pad-lint-python`, `pad-verifier-version` |
| `/memory show` | Le contexte du kit, puis ton `GEMINI.md` personnel avec les options |
| `/pad:verifier` | Tableau des contrôles, sans KO (les contrôles de repo viendront à la section 2) |

---

## 2. Installer dans un projet

Une fois par repo. Le kit ne contient aucun projet rempli : tu pars des modèles de `modeles\projet\`.
Dans les commandes, `<repo>` est le dossier du repo (ex. `C:\dev\mon-projet\mon-api`) et `<kit>` est
`$env:USERPROFILE\.gemini\extensions\kit-pad`.

1. **Copier les modèles à la racine du repo**, sans écraser l'existant, puis renommer le `GEMINI.md` :
   ```powershell
   robocopy "<kit>\modeles\projet" "<repo>" /E /XC /XN /XO
   Rename-Item "<repo>\GEMINI.md.modele" "GEMINI.md"
   ```
   (Si le repo a déjà un `GEMINI.md`, fusionne le modèle à la main au lieu de renommer.)
2. **Remplir** `GEMINI.md` (dont la ligne `Standards techniques : front`, `back` ou `front, back`) et
   `.gemini\projet\contexte.md`, `regles-metier.md`, `erreurs-connues.md`. Comment : [section 6](#6-décrire-un-projet).
3. **Indiquer le dossier des US** dans `.gemini\projet\specs.md` : chemin absolu avec des `/`, à côté des
   repos (ex. `- racine_specs: C:/dev/mon-projet/specs`).
4. **Créer le dossier des US**, une fois par projet, sans écraser un fichier existant :
   ```powershell
   robocopy "<kit>\modeles\specs" "C:\dev\mon-projet\specs" /E /XC /XN /XO
   ```
5. **Ajouter ce dossier** à `includeDirectories` de `settings.json` (section 1.4), ex. `"C:/dev/mon-projet/specs"`.
6. **Exclure le contexte de Git**, localement (rien ne sera commité, les `.gitignore` partagés restent intacts) :
   ```powershell
   Add-Content "<repo>\.git\info\exclude" "/GEMINI.md", "/.gemini/"
   ```
   Si le dossier des US est **dans** un repo, ajoute aussi son chemin relatif (ex. `/docs/specs/`).
7. **Lancer `gemini` dans le repo**, accepter la confiance du dossier, puis `/pad:verifier` : aucun KO.

**Plusieurs repos pour un même projet** (back et front) : remplis le profil une fois, garde-le dans un
dossier personnel (ou un dépôt dédié au projet) et recopie-le dans chaque repo ; seul `GEMINI.md`
diffère d'un repo à l'autre. Le dossier des US est commun. En mode équipe, ce profil sera commité dans
les repos et se mettra à jour avec `git pull`.

---

## 3. Au quotidien

| Je veux… | Je fais… |
|---|---|
| Développer une fonctionnalité | Je la décris normalement. Gemini cadre, pose ses questions, attend « validé » |
| Respecter les standards | Rien : Gemini active `standards-front` ou `standards-back` avant d'écrire du code |
| Forcer un cadrage complet | `/cadrer <demande>` ou `#cadrage` dans le message |
| Une petite correction sans cadrage | J'ajoute `#sans-cadrage` dans le message |
| Valider un cadrage | « validé », « go », « ok pour le dev », ou `/cadrage:valider` |
| Reprendre un cadrage (autre repo, autre jour) | `/cadrage:statut` |
| Ajouter une User Story | `/us:nouvelle F03 <texte collé>` |
| Voir mes User Stories | `/us:lister` (ou `/us:lister F03`) |
| Challenger une User Story | `/us:analyser F03/US-12` |
| Vérifier que mon code respecte les US | `/us:verifier F03/US-12` |
| Faire relire mon code | « demande au relecteur de relire mes changements » |
| Évaluer un fichier par rapport aux standards | `/evaluer <chemin>` |
| Comprendre une erreur ou un test qui échoue | `/test:diagnostiquer <sortie collée>` |
| Répondre à un commentaire de MR | `/revue:repondre <commentaire collé>` |
| Préparer commits et MR | `git add …` puis `/livrer` |
| Comprendre un fichier ou un concept | `/expliquer <chemin ou sujet>` |
| Résumer ma branche | `/resume:chef-projet` ou `/resume:tech-lead` |
| Changer les options | `/pad:options` |
| Voir ma version du kit | `/pad:version` |
| Contrôler mon installation | `/pad:verifier` |

**Bon réflexe** : si Gemini se trompe deux fois de la même façon, ajoute la règle dans le contexte du
projet (section 6) plutôt que de la répéter dans chaque message.

---

## 4. User Stories et cadrage

### 4.1 Le dossier des User Stories
Il est **hors des repos** (à côté d'eux), donc jamais commité, et partagé par le back et le front.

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

### 4.2 Ajouter une User Story
1. Copie le texte de l'US depuis l'outil de spécification.
2. `/us:nouvelle F03 <texte collé>` : Gemini met le texte au modèle, numérote règles et critères,
   **liste ce qui manque ou est ambigu sans rien inventer**, puis écrit le fichier après ton accord
   (statut `brouillon`).
3. Ajoute les maquettes dans `maquettes\`, complète `source` et `copie_le`, passe le statut à `validée`.

### 4.3 Citer une User Story dans un message
`US-12`, `F03/US-12`, `F03` (toute la feature), ou `@<chemin du fichier>`.
Exemple : « Implémente F03/US-12 côté back ». Gemini lit aussi la feature et les maquettes.
Une maquette donne **la forme** (disposition, libellés) ; si elle contredit le texte, **le texte gagne**.

### 4.4 Comment se passe un cadrage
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

Le plan place chaque nouveau fichier selon les standards et ordonne les étapes back
(modèle → migration → schéma → service → permissions → route → tests). Après ta validation, Gemini code
**étape par étape**. S'il découvre un imprévu, il s'arrête et te propose d'amender le cadrage. À la fin :
`/us:verifier`, puis `/livrer`.

Deux repos (back et front) : le même cadrage sert aux deux. Dans chaque repo, Gemini ne fait que les
étapes de ce repo ; dans l'autre, `/cadrage:statut` permet de reprendre.

Les cadrages sont la **mémoire du projet** : Gemini ne se souvient pas des conversations, mais il relit
les cadrages de la feature avant d'en ouvrir un nouveau.

### 4.5 Options
Fichier `%USERPROFILE%\.gemini\pad\options.md` (données locales, jamais touché par une mise à jour) :

| Option | Par défaut | Effet |
|---|---|---|
| `cadrage_automatique` | activé | Cadre dès que tu décris une fonctionnalité |
| `controle_ecarts_us` | activé | Compare chaque demande aux US concernées |
| `garde_fou_cadrage` | désactivé | Voir 4.6 |
| `lint_python` | désactivé | Lance `ruff` après chaque écriture d'un fichier Python (avertissement) |
| `verification_version` | activé | Signale au démarrage une nouvelle version du kit (section 7) |

Change-les avec `/pad:options cadrage off` (ou `us`, `garde-fou`, `lint`, `version` + `on|off`), ou à la
main, puis `/memory reload`. Pour **un seul message** : `#sans-cadrage`, `#sans-us`, `#cadrage`.

### 4.6 Garde-fou (optionnel)
Les règles de cadrage sont des consignes : le modèle peut les oublier. Pour un vrai blocage :
`/pad:options garde-fou on`. Tant qu'un cadrage est ouvert sans validation, Gemini ne peut écrire que
dans le dossier des US du projet et dans `%USERPROFILE%\.gemini\pad\`. Débloquer à la main : mets
`{"statut": "aucun"}` dans `%USERPROFILE%\.gemini\pad\etat-cadrage.json`.

### 4.7 Limites à connaître
- Les US sont des **copies** : elles peuvent dériver de la source. Gemini rappelle la date de copie et
  suggère de revérifier au-delà de 30 jours.
- Le dossier des US est **local** : il n'est ni partagé avec l'équipe ni sauvegardé par Git.
  Sauvegarde-le toi-même.
- Le garde-fou n'empêche pas Gemini de se déclarer lui-même « validé » : relis ce qu'il fait.

---

## 5. Standards techniques front et back

### 5.1 Ce qu'ils couvrent
| Skill | Règles | Contenu |
|---|---|---|
| `standards-front` | `F-01` à `F-60` | Angular standalone et signals : arborescence `core` / `features` / `shared`, modèles, services API, stores, composants de page et réutilisables, formulaires, templates, SCSS, accessibilité (RGAA) |
| `standards-back` | `B-01` à `B-51` | FastAPI, SQLAlchemy, Pydantic, Alembic, pytest : arborescence, modèles, schémas, services, routes, permissions, contrat d'erreur, audit, migrations, tests |

Chacun se termine par une **grille d'évaluation** (règles à vérifier par type de fichier).

### 5.2 Quand Gemini les active
Avant d'écrire, de modifier, d'évaluer ou de relire du code, une fois par session, selon la ligne
`Standards techniques` du `GEMINI.md` du repo (`front`, `back` ou `front, back`). Sans cette ligne, il
déduit la partie de la stack et te le signale. L'agent `relecteur` et `/evaluer` les utilisent aussi.

### 5.3 Ordre de priorité
**Contexte du projet** > **code existant du module** > **standards** > règles générales.
Si un standard contredit le code en place, Gemini suit le code existant et signale l'écart, sans
« corriger » l'existant de lui-même.

### 5.4 Citer une règle
Dans une demande ou une revue : « respecte F-22 », « pourquoi B-29 ici ? ». Gemini cite lui-même les
identifiants dans ses relectures et évaluations (« Règle : B-29 »).

### 5.5 Compléter pour mon projet
Les standards sont génériques. Ce qui est propre au projet va dans la rubrique **« Spécificités
techniques du projet »** de `.gemini\projet\contexte.md` : chemins réels, noms des modules de
permissions et des services transverses, codes d'erreur, politique de tests, commandes. Elle complète
les standards sans les modifier.

### 5.6 Proposer une évolution
Une règle à ajouter ou à corriger : merge request sur le dépôt du kit (voir [MAINTENANCE.md](MAINTENANCE.md)).
Ne modifie jamais les standards dans ton clone.

---

## 6. Décrire un projet

Gemini ne sait de ton projet que ce qu'il lit : le code (quand il ouvre des fichiers) et les fichiers
de contexte (à chaque message). **Écris ce que le code ne dit pas** : ce qu'un nouveau développeur
compétent mettrait trois semaines à découvrir.

### 6.1 Les fichiers à remplir (dans chaque repo)

| Fichier | Contient | Taille max |
|---|---|---|
| `GEMINI.md` | Stack, commandes exactes (lancer, tester, lint, build), `Standards techniques`, dossiers clés, règles techniques essentielles, skills du repo | 60 lignes |
| `.gemini\projet\contexte.md` | Le produit en bref, les repos, la branche cible, les conventions, les spécificités techniques, les fichiers à ne pas toucher, les pièges fréquents | 60 lignes |
| `.gemini\projet\regles-metier.md` | Concepts métier, règles de gestion, statuts, droits par rôle, codes d'erreur, glossaire | 150 lignes |
| `.gemini\projet\erreurs-connues.md` | Erreurs récurrentes : message exact → cause → solution | libre |
| `.gemini\projet\specs.md` | Chemin du dossier des US | 1 ligne |
| `.gemini\protected-files.txt` | Fichiers que Gemini ne doit pas modifier sans accord (un motif par ligne, ex. `**/tests/conftest.py`) | — |
| `.gemini\protected-branches.txt` | Branches partagées en plus de `main`, `master`, `develop` | — |
| `.gemini\skills\<nom>\SKILL.md` | Un savoir-faire répétitif propre au projet (modèle : `modeles\skill-projet\SKILL.md.modele`) | 120 lignes |

Les contextes sont envoyés à **chaque** message : reste court. Le détail va dans un skill ou dans
`erreurs-connues.md`. Ne recopie pas les standards : complète-les (section 5.5).

### 6.2 Écrire une bonne règle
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

### 6.3 Les questions à te poser
- **Produit** : à quoi sert-il, pour qui ? Quels sont les 3 à 5 concepts centraux ? Quels mots ont un
  sens particulier ici ?
- **Règles** : quelles règles ne se voient pas dans une seule fonction (unicité, statuts, calculs) ?
  Qui a le droit de faire quoi ? Quels codes d'erreur le front attend-il ?
- **Organisation** : quels repos, qui possède quoi, quels fichiers ne pas toucher, quelle branche cible ?
- **Technique** : commandes exactes ? Meilleur fichier exemple à imiter ? Ce qui est déprécié ?
- **Pièges** : quelles erreurs reviennent ? Que casse un nouveau la première semaine ?

### 6.4 Créer un skill de projet
Copie `modeles\skill-projet\SKILL.md.modele` dans `<repo>\.gemini\skills\<nom>\SKILL.md`. Le champ
`name` doit être égal au nom du dossier. La **description** est le seul texte que Gemini lit pour
décider d'utiliser le skill : décris la tâche et liste les mots déclencheurs.

### 6.5 Tester ton contexte
Dans le repo : `/memory reload`, puis pose trois questions dont tu connais la réponse (« qui peut
supprimer un X ? », « quelle commande lance les tests ? »). Les réponses doivent venir de ton contexte.

---

## 7. Mettre à jour le kit

- **Au démarrage**, au plus une fois par jour, Gemini t'affiche « Kit X installé, Y disponible » s'il y a
  une nouvelle version, ou te prévient si des fichiers du clone ont été modifiés. Il ne met jamais rien
  à jour lui-même. (Option `verification_version`.)
- **`/pad:version`** : version installée, dernière disponible, et ce qui change, rubriques « À faire »
  en premier. `/pad:version maj` rafraîchit sans attendre le lendemain.
- **Mettre à jour** :
  ```powershell
  git -C "$env:USERPROFILE\.gemini\extensions\kit-pad" pull
  ```
  Lis la rubrique **« À faire à la mise à jour »** de la version dans [CHANGELOG.md](CHANGELOG.md),
  applique-la (le plus souvent : rien), puis relance Gemini.
- **Revenir à une version précédente** :
  ```powershell
  git -C "$env:USERPROFILE\.gemini\extensions\kit-pad" checkout v1.0.0
  ```
  Revenir à la dernière : `checkout main` puis `pull`.
- **Ne modifie jamais le clone** : une amélioration se propose au mainteneur. Tes réglages, tes projets
  et tes US sont dans d'autres dossiers et ne sont jamais touchés par une mise à jour.

---

## 8. Référence

### 8.1 Commandes

| Commande | Rôle |
|---|---|
| `/cadrer <demande>` | Cadrage complet, quelle que soit l'option |
| `/cadrage:valider [cadrage]` | Valide le cadrage en cours et démarre l'étape 1 |
| `/cadrage:statut [filtre]` | Cadrages en cours ou validés, avec leur avancement |
| `/us:nouvelle <Fxx> <texte>` | Crée une US au modèle (brouillon, après accord) |
| `/us:lister [Fxx]` | Tableau des features et US |
| `/us:analyser <US>` | Analyse critique d'une US, sans code |
| `/us:verifier <US>` | Conformité des changements de la branche aux US |
| `/evaluer <fichier>` | Évaluation par rapport aux standards et aux conventions du projet |
| `/livrer` | Commits conventionnels + description de MR |
| `/revue:repondre <commentaire>` | Analyse, correction et réponse à un relecteur |
| `/test:diagnostiquer <sortie>` | Diagnostic d'une erreur |
| `/expliquer <cible>` | Explication pédagogique, par blocs |
| `/resume:chef-projet [branche]` | Résumé non technique de la branche |
| `/resume:tech-lead [branche]` | Résumé technique avec diagrammes |
| `/pad:options […]` | Affiche ou modifie les options |
| `/pad:version [maj]` | Version installée et disponible, ce qui change |
| `/pad:verifier` | Contrôle de l'installation (poste et repo), lecture seule |

### 8.2 Skills et agents

| Élément | Rôle |
|---|---|
| Skill `cadrer-evolution` | Classer la demande, cadrer, valider, coder par étapes |
| Skill `user-stories` | Retrouver une US, lire feature et maquettes, contrôler les écarts |
| Skill `standards-front` | Standards Angular (`F-01` à `F-60`) |
| Skill `standards-back` | Standards FastAPI / SQLAlchemy / Alembic / pytest (`B-01` à `B-51`) |
| Skill `traiter-revue-mr` | Traiter un commentaire de relecteur |
| Skill `diagnostiquer-erreur` | Diagnostiquer une erreur, un test ou un build |
| Agent `relecteur` | Relecture exigeante, en lecture seule, selon les standards et le contexte du projet |
| Agent `verificateur-us` | Code ↔ US, règle par règle, écarts acceptés exclus |

### 8.3 Hooks et options

| Hook | Quand | Rôle | Option |
|---|---|---|---|
| `pad-protect-files` | Avant une écriture | Bloque les fichiers protégés (listes du kit, personnelle, du repo) et les migrations Alembic existantes | toujours actif |
| `pad-gate-cadrage` | Avant une écriture | Bloque le code pendant un cadrage non validé | `garde_fou_cadrage` |
| `pad-guard-git-push` | Avant une commande shell | Bloque le push forcé, le push vers une branche partagée et `--no-verify` | toujours actif |
| `pad-lint-python` | Après une écriture | `ruff check` sur le fichier Python modifié | `lint_python` |
| `pad-verifier-version` | Au démarrage | Signale une nouvelle version ou un clone modifié | `verification_version` |

Les hooks lisent les options à chaque appel : un changement prend effet tout de suite.

### 8.4 Les trois zones

| Zone | Emplacement | Contenu | À la mise à jour du kit |
|---|---|---|---|
| **Code du kit** | `%USERPROFILE%\.gemini\extensions\kit-pad\` | méthode, commandes, skills, agents, hooks, standards, modèles | `git pull` ; jamais modifié à la main |
| **Données locales** | `%USERPROFILE%\.gemini\pad\`, `%USERPROFILE%\.gemini\GEMINI.md`, `%USERPROFILE%\.gemini\settings.json` | options, état du cadrage, listes protégées personnelles, cache de version | jamais touché |
| **Projet** | chaque repo (`GEMINI.md`, `.gemini\…`) + dossier des US à côté des repos | contexte, règles métier, US, cadrages | jamais touché |

### 8.5 Arborescence du dépôt
```
kit-pad\
├── gemini-extension.json      manifeste de l'extension (nom, version)
├── GEMINI.md                  méthode de travail, chargée à chaque message
├── README.md  CHANGELOG.md  MAINTENANCE.md  RECETTE.md
├── commands\                  les 17 commandes
├── skills\                    les 6 skills
├── agents\                    relecteur, verificateur-us
├── hooks\                     hooks.json, scripts Python, defaults\ (listes protégées du kit)
└── modeles\                   jamais chargé par Gemini
    ├── donnees-locales\       → %USERPROFILE%\.gemini\ (une fois par poste)
    ├── projet\                → chaque repo
    ├── specs\                 → dossier des US, une fois par projet
    └── skill-projet\          → modèle de skill de projet
```

---

## 9. Dépannage

| Symptôme | Solution |
|---|---|
| `kit-pad` absent de `/extensions list` | Vérifie le chemin exact `%USERPROFILE%\.gemini\extensions\kit-pad\gemini-extension.json`, puis relance Gemini |
| Commandes en double, ou préfixées `/kit-pad.` | Restes de l'ancienne installation : [section 10](#10-migrer-depuis-lancienne-installation) ; `/pad:verifier` les liste |
| Un hook échoue avec « python introuvable » | Installe Python 3 ou ajoute-le au PATH, puis relance Gemini ; si seul `py` existe, signale-le au mainteneur |
| `python` ouvre le Microsoft Store | Paramètres → Applications → Alias d'exécution : désactive « python.exe » |
| Le message de nouvelle version ne s'affiche jamais | Option `verification_version` activée ? Accès au GitLab depuis le poste (`git -C <kit> fetch`) ? Sinon `/pad:version maj` |
| Conflit au `git pull` | Le clone a été modifié : `git -C <kit> status`, puis `git -C <kit> restore .` (ou `stash`), et recommence |
| Gemini ne trouve pas les standards, les options ou les US | Dossier absent de `context.includeDirectories` (sections 1.4 et 2) ; dépannage immédiat : `/directory add <dossier>` |
| Le skill de standards n'est pas activé | Ajoute la ligne `Standards techniques : front`, `back` ou `front, back` dans le `GEMINI.md` du repo |
| Le contexte n'apparaît pas dans `/memory show` | Lance `gemini` depuis le repo, puis `/memory reload` ; options absentes : vérifie la ligne `@./pad/options.md` de ton `GEMINI.md` personnel |
| Skills du projet absents de `/skills list` | Accepte la confiance du dossier quand Gemini la demande, puis `/skills reload` |
| Un agent échoue sur un outil inconnu | Signale-le au mainteneur avec la sortie de `/tools` (correctif du kit) |
| Un hook bloque une action légitime | `/hooks disable <nom>` le temps de l'action, ou ajuste ta liste `protected-*.txt` |
| Gemini est bloqué par le garde-fou | Valide le cadrage, ou remets `{"statut": "aucun"}` dans `.gemini\pad\etat-cadrage.json` |
| `settings.json` refusé au démarrage | JSON invalide (virgule en trop, commentaire) : corrige la ligne indiquée |

---

## 10. Migrer depuis l'ancienne installation

Pour qui avait installé le kit avec `install.py` (fichiers copiés dans `%USERPROFILE%\.gemini\`). Sans
cette migration, les commandes et les hooks existeraient en double.

1. **Sauvegarder** le dossier `%USERPROFILE%\.gemini\` (copie complète ailleurs).
2. **Supprimer** de `%USERPROFILE%\.gemini\` les anciens fichiers du kit, et seulement eux :
   - `skills\cadrer-evolution\`, `skills\diagnostiquer-erreur\`, `skills\traiter-revue-mr\`, `skills\user-stories\` ;
   - `commands\cadrer.toml`, `commands\evaluer.toml`, `commands\expliquer.toml`, `commands\livrer.toml`,
     `commands\cadrage\statut.toml`, `commands\cadrage\valider.toml`, `commands\kit\options.toml`,
     `commands\resume\chef-projet.toml`, `commands\resume\tech-lead.toml`, `commands\revue\repondre.toml`,
     `commands\test\diagnostiquer.toml`, `commands\us\analyser.toml`, `commands\us\lister.toml`,
     `commands\us\nouvelle.toml`, `commands\us\verifier.toml` (puis les sous-dossiers devenus vides) ;
   - `agents\relecteur.md`, `agents\verificateur-us.md` ;
   - `hooks\protect_files.py`, `hooks\guard_git_push.py`, `hooks\gate_cadrage.py`, `hooks\lint_python.py`,
     `hooks\protected-files.txt`, `hooks\protected-branches.txt`.
3. **Remplacer** `%USERPROFILE%\.gemini\GEMINI.md` (c'était la copie de l'ancien socle) par le contenu de
   `modeles\donnees-locales\GEMINI.md.modele`, après avoir récupéré tes éventuels ajouts personnels.
4. **Dans `settings.json`** : supprimer les hooks dont le `name` commence par `kit-` (bloc `hooks`).
   Dans `context.includeDirectories`, remplacer `…/.gemini/kit` par `C:/Users/<TON_LOGIN>/.gemini/pad`
   et ajouter `C:/Users/<TON_LOGIN>/.gemini/extensions/kit-pad` (garder la racine des US de tes projets).
5. **Renommer** le dossier `%USERPROFILE%\.gemini\kit\` en `%USERPROFILE%\.gemini\pad\` : tu gardes
   ainsi `options.md`, `etat-cadrage.json` et `racines-specs.txt`. Dans `pad\options.md`, ajoute
   `- lint_python: désactivé` et `- verification_version: activé`. Si tu avais ajouté des motifs dans les
   anciennes listes `hooks\protected-*.txt`, déplace-les dans `pad\protected-files.txt` /
   `pad\protected-branches.txt` (modèles dans `modeles\donnees-locales\pad\`).
6. **Cloner** l'extension (section 1.2), **ajouter** la section `Standards techniques` dans le `GEMINI.md`
   de chaque repo (modèle : `modeles\projet\GEMINI.md.modele`), relancer Gemini, puis `/pad:verifier`.

---

## 11. Annexes

### 11.1 À renseigner au déploiement
| Repère | Où | Valeur |
|---|---|---|
| `<URL_DU_DEPOT_KIT>` | ce README, [RECETTE.md](RECETTE.md), `commands/pad/verifier.toml` | adresse du dépôt du kit sur le GitLab interne |

Le premier déploiement suit [RECETTE.md](RECETTE.md).

### 11.2 Points à confirmer
Confirmés hors poste client, avec Gemini CLI 0.71.1 : clone reconnu sans `gemini extensions install`,
`gemini extensions validate` accepte l'extension, option `--ref` disponible, hook `SessionStart` de
l'extension exécuté (`${extensionPath}`, `${/}`, matcher `startup`). À confirmer sur un poste
(tests dans [RECETTE.md](RECETTE.md)) :
- `gemini extensions install` avec une URL de GitLab interne ;
- les sous-agents d'une extension (fonctionnalité en preview) et leurs outils (`read_file`, `glob`,
  `grep_search`, `list_directory`, `run_shell_command`) ;
- les hooks d'outils de l'extension (avant / après une écriture, avant une commande shell), une
  éventuelle demande de consentement, et `${extensionPath}` avec des espaces sous Windows ;
- l'affichage du message `systemMessage` au démarrage ;
- l'ordre de chargement du `GEMINI.md` de l'extension et du `GEMINI.md` personnel ;
- `context.includeDirectories` lu depuis `~/.gemini/settings.json`, pour l'extension comme pour les US ;
- le comportement exact en cas de commande en double (préfixe `/kit-pad.` d'après la documentation).

### 11.3 Traçabilité des règles User Stories et cadrage

| Règle | Contenu | Fichier(s) |
|---|---|---|
| US1 | Le dossier des US est la référence commune back/front, hors Git | modeles/specs/README.md, README (section 2), user-stories, /pad:verifier |
| US2 | Résoudre `US-xx`, `Fxx/US-xx`, `Fxx`, `@chemin` ; demander si ambigu | GEMINI.md, user-stories, verificateur-us |
| US3 | Seules les US `validée` font foi ; `brouillon` = avertissement ; `obsolète` ignorée | user-stories, verificateur-us, modeles/specs/README.md |
| US4 | Lire la feature parente et les maquettes ; maquette = forme, texte prévaut | user-stories, verificateur-us, modeles/specs/README.md |
| US5 | Contrôle des écarts avant de coder : tableau et trois options | GEMINI.md, user-stories, cadrer-evolution, commands/cadrer.toml |
| US6 | Ne jamais modifier une US ni son statut sans accord | user-stories, commands/us/nouvelle.toml, modeles/specs/README.md |
| US7 | Signaler l'âge de la copie (`copie_le`) dans tout rapport d'écart | user-stories, verificateur-us, commands/us/lister.toml |
| CAD1 | Classer chaque demande : complet / léger / aucun | GEMINI.md, cadrer-evolution |
| CAD2 | Cadrage complet persisté au modèle imposé | cadrer-evolution, commands/cadrer.toml, modeles/specs/_modeles/cadrage.md |
| CAD3 | Lire les cadrages existants de la feature avant d'en ouvrir un | cadrer-evolution, relecteur |
| CAD4 | Pas de code avant validation explicite du cadrage entier | GEMINI.md, cadrer-evolution, commands/cadrage/valider.toml, hooks/gate_cadrage.py |
| CAD5 | Coder étape par étape ; s'arrêter sur tout écart au cadrage | GEMINI.md, cadrer-evolution, commands/cadrage/valider.toml |
| CAD6 | Statut du cadrage : en_cours → validé → réalisé / abandonné | cadrer-evolution, commands/cadrage/valider.toml, commands/cadrage/statut.toml |
| CAD7 | Un cadrage multi-repos ne réalise que les étapes du repo courant | cadrer-evolution, commands/cadrage/valider.toml, commands/cadrage/statut.toml |
| OPT1 | Respecter `options.md` et les surcharges ; annoncer toute étape sautée | GEMINI.md, modeles/donnees-locales/pad/options.md, commands/pad/options.toml, cadrer-evolution, user-stories, hooks/_commun.py |

### 11.4 Traçabilité des standards

| Règles | Définies dans | Utilisées par |
|---|---|---|
| `F-01` à `F-60` | skills/standards-front/SKILL.md | GEMINI.md (activation), agents/relecteur.md (lecture + citation), commands/evaluer.toml (grille), skills/cadrer-evolution (placement, sections 1 et 6) |
| `B-01` à `B-51` | skills/standards-back/SKILL.md | GEMINI.md (activation, renvois B-19 et B-50), agents/relecteur.md (lecture + citation, renvois B-15 à B-51), commands/evaluer.toml (grille), skills/cadrer-evolution (placement section 1, ordre du mode d'emploi) |
