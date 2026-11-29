# Kit PAD (`kit-pad`)

## 1. Le Kit PAD en bref
L'extension Gemini CLI de l'équipe de développement **PAD**. Elle :
- applique **automatiquement** des standards techniques front (Angular) et back (FastAPI, SQLAlchemy,
  Alembic, pytest) dès que Gemini écrit, modifie ou relit du code ;
- **cadre** une demande et la confronte à tes User Stories, **à la demande** (`/cadrer`) ;
- **vérifie** ton code par rapport aux US, **à la demande** (`/us:verifier`) ;
- prépare commits, description de MR, réponses aux relecteurs et résumés ;
- protège certains fichiers et les branches partagées.

Chaque session démarre en **Plan Mode**, en lecture seule : rien n'est modifié sans un plan que tu as
approuvé.

```
/cadrer → Gemini lit le code et les US → plan fonctionnel + technique → tu challenges → tu approuves dans la fenêtre → code étape par étape → /us:verifier → /livrer
```

## 2. Installer sur mon poste
Une fois par poste, dans **PowerShell**. Prérequis : `gemini`, `git` (avec accès au GitLab) et `python`
dans le PATH (pour les garde-fous). `<URL_DU_DEPOT_KIT>` est l'adresse du dépôt du kit sur le GitLab.

1. Cloner le kit (ne jamais modifier ce dossier à la main) :
   ```powershell
   git clone <URL_DU_DEPOT_KIT> "$env:USERPROFILE\.gemini\extensions\kit-pad"
   ```
2. Dans `%USERPROFILE%\.gemini\settings.json` (le créer s'il n'existe pas), ajouter ces blocs,
   chemins absolus avec des `/` :
   ```json
   {
     "general": { "defaultApprovalMode": "plan" },
     "context": {
       "includeDirectories": ["C:/Users/<TON_LOGIN>/.gemini/extensions/kit-pad"]
     }
   }
   ```
   `defaultApprovalMode` fait démarrer chaque session en Plan Mode. Le dossier `spec` de chaque projet
   s'ajoutera à `includeDirectories` (section 3).
3. Relancer `gemini`, puis contrôler :

| Commande | Résultat attendu |
|---|---|
| `/extensions list` | `kit-pad (1.1.0)`, activée |
| `/skills list` | 6 skills : `cadrer-evolution`, `user-stories`, `traiter-revue-mr`, `diagnostiquer-erreur`, `standards-front`, `standards-back` |
| `/commands list` | les 12 commandes de la section 4 |
| menu `/` | les commandes marquées `[Commande PAD]`, les skills marqués `[Skill]` |
| au démarrage | le mode affiché est **Plan** ; `Shift+Tab` fait défiler Default → Auto-Edit → Plan |
| `/hooks panel` | 2 hooks : `pad-protect-files`, `pad-guard-git-push` |
| `/memory show` | la méthode du Kit PAD |

## 3. Installer dans un projet
Une fois par repo.

1. Dans le repo, lancer `gemini` puis **`/init`** : Gemini analyse le repo et crée son `GEMINI.md`.
2. Ajouter à la main, à la fin de ce `GEMINI.md`, le bloc **« Kit PAD »** :
   ```markdown
   ## Kit PAD
   - Standards techniques : back
   - Racine des US : C:/dev/mon-projet/spec
   - Branche cible : develop
   - Commandes : tests `uv run pytest`, lint `uv run ruff check`, build `…`
   - Ne pas modifier sans accord : `tests/conftest.py`, `services/partage.py`
   - Erreurs connues : « column x does not exist » → migration non jouée → `uv run alembic upgrade head`
   ```
   - *Standards techniques* : `front`, `back` ou `front, back` — active le bon standard.
   - *Racine des US* : chemin absolu du dossier `spec` du projet, avec des `/`, **hors du repo** (à côté).
     Absente, relative ou dans le repo : Gemini n'écrit rien et te demande le chemin.
   - *Branche cible* : branche de destination des MR (rebase, résumés, vérification des US).
   - *Commandes* : commandes exactes que Gemini lance pour vérifier son travail.
   - *Ne pas modifier sans accord* : fichiers partagés ou sensibles.
   - *Erreurs connues* : une ligne par erreur récurrente, « message exact » → cause → solution.

   Tes règles métier, si tu en as, vont dans le même `GEMINI.md`, sous tes propres titres.
3. Une fois par projet, copier le dossier des US **à côté des repos**, sans écraser l'existant, puis
   ajouter son chemin à `includeDirectories` (section 2) :
   ```powershell
   robocopy "$env:USERPROFILE\.gemini\extensions\kit-pad\spec" "C:\dev\mon-projet\spec" /E /XC /XN /XO
   ```
4. Exclure le contexte de Git, en local (les `.gitignore` partagés restent intacts) :
   ```powershell
   Add-Content "<repo>\.git\info\exclude" "/GEMINI.md"
   ```
   Par sécurité, exclus aussi un éventuel `spec` créé dans le repo : `Add-Content "<repo>\.git\info\exclude" "/spec/"`.
   Ajoute aussi `/.gemini/` si tu crées des listes protégées (section 7).
5. Relancer `gemini` dans le repo, accepter la confiance du dossier, puis `/memory show` : le bloc
   « Kit PAD » apparaît.

Plusieurs repos pour un projet (back et front) : un `GEMINI.md` par repo, le même dossier `spec` pour tous.

## 4. Au quotidien

| Je veux… | Je fais… |
|---|---|
| Cadrer une demande avant de coder | `/cadrer ajouter la suppression en masse des commandes (F03/US-12)` |
| Approuver un plan | Dans la **fenêtre d'approbation** ; choisis « Yes, manually accept edits » pour confirmer chaque fichier modifié |
| Juste lancer des tests ou une commande, sans plan | `Shift+Tab` jusqu'à Default, puis retour en Plan |
| Ajouter une User Story | `/us:nouvelle F03 <texte collé depuis l'outil de spécification>` |
| Voir mes US et mes cadrages à poursuivre | `/us:lister` ou `/us:lister F03` |
| Challenger une User Story | `/us:analyser F03/US-12` |
| Vérifier que mon code respecte les US | `/us:verifier F03/US-12` |
| Évaluer un fichier par rapport aux standards | `/evaluer src/app/core/stores/commande.store.ts` |
| Comprendre une erreur ou un test qui échoue | `/test:diagnostiquer <sortie collée>` |
| Répondre à un commentaire de MR | `/revue:repondre <commentaire collé>` |
| Préparer commits et MR | `git add …` puis `/livrer` |
| Comprendre un fichier ou un concept | `/expliquer src/services/commande.py` |
| Résumer ma branche pour le chef de projet | `/resume:chef-projet` |
| Résumer ma branche pour le tech lead | `/resume:tech-lead` |
| Faire relire mon code | « demande au relecteur de relire mes changements » (agent `relecteur`) |
| Respecter les standards | Rien : c'est automatique |

Une demande **sans** `/cadrer` donne un plan simple, à approuver, sans procédure de cadrage. Les skills
apparaissent aussi dans le menu en `/kit-pad:<nom>` : préfère les commandes `[Commande PAD]`.

## 5. User Stories et cadrage

**Le dossier `spec`** (hors des repos, jamais commité, partagé par le back et le front) :
```
spec\
├── README.md                      mode d'emploi
├── _modeles\                      feature.md, user-story.md, cadrage.md
├── F03-gestion-commandes\
│   ├── feature.md                 objectif, liste des US, règles transverses
│   ├── US-12-annuler-commande.md  règles RG-01…, critères CA-01… (Gherkin)
│   ├── maquettes\US-12-detail.png
│   └── cadrages\2026-11-28-annulation.md
└── _hors-feature\cadrages\
```
Statut d'une US : `validée` (fait foi), `brouillon` (simple contexte), `obsolète` (ignorée). Gemini ne
modifie jamais une US ni son statut sans ton accord. L'exemple `F00-exemple` est `obsolète` exprès.

**Ajouter une US** : `/us:nouvelle F03 <texte collé>`. Gemini met le texte au modèle, numérote règles et
critères, liste ce qui manque sans rien inventer, et écrit le fichier après accord (`brouillon`). Ajoute
les maquettes, complète `source` et `copie_le`, puis passe l'US en `validée`.

**Citer une US** dans une demande ordinaire (« implémente F03/US-12 côté back ») : Gemini la lit, avec sa
feature et ses maquettes, et la suit. Si ta demande la contredit franchement, il le dit en une ligne
dans son plan.

**Cadrer** : `/cadrer <demande>` (sans texte, Gemini te demande la description et attend).
1. En Plan Mode, Gemini lit le code, les US et les cadrages précédents de la feature, **sans rien modifier**.
2. Il te montre les écarts avec les US et te fait choisir pour chacun : **(a)** suivre l'US, **(b)** suivre
   ta demande et consigner l'écart, **(c)** poser la question au métier. Il pose ses questions bloquantes.
3. Il rédige un plan en deux parties : **A — fonctionnel** (besoin, règles, cas limites, écarts,
   questions) et **B — technique** (existant, impacts back et front, étapes, tests, risques).
4. Tu le challenges : commente dans la fenêtre d'approbation, il révise, autant de fois que nécessaire.
   Un « ok » dans la conversation ne vaut pas approbation.
5. Tu l'**approuves dans la fenêtre**. Gemini enregistre alors le cadrage dans `spec\<feature>\cadrages\`
   (statut `validé`), puis code **étape par étape**. Au moindre imprévu, il repasse en Plan Mode pour
   faire approuver l'amendement.

**Vérifier** : `/us:verifier F03/US-12` confie à l'agent `verificateur-us` la comparaison des changements
de ta branche aux règles de l'US (écarts acceptés exclus).

**Plusieurs repos** : un cadrage `back, front` sert aux deux repos ; dans chacun, Gemini ne fait que ses
étapes. Dans l'autre repo, `/us:lister` retrouve le cadrage, puis `/cadrer <chemin du cadrage>` le reprend.

**Limites** : les US sont des copies locales de l'outil de spécification (vérifie-les si `copie_le` est
ancien) et le dossier `spec` n'est ni partagé ni sauvegardé par Git.

## 6. Standards techniques front et back
- **Contenu** : `standards-front` (règles `F-01` à `F-60` : arborescence, modèles, services, stores,
  composants, formulaires, templates, SCSS, accessibilité) et `standards-back` (règles `B-01` à `B-51` :
  modèles, schémas, services, routes, permissions, erreurs, migrations, tests). Chacun se termine par une
  grille d'évaluation par type de fichier.
- **Activation** : automatique avant d'écrire, de modifier, d'évaluer ou de relire du code, selon la ligne
  `Standards techniques` du bloc « Kit PAD ». Le relecteur et `/evaluer` les utilisent aussi.
- **Priorité** : contexte du projet (ton `GEMINI.md`) > code existant du module > standards. Un écart avec
  le code en place est signalé, pas « corrigé » d'office.
- **Citer une règle** : « respecte F-22 », « pourquoi B-29 ici ? ». Gemini cite les identifiants dans ses
  relectures et évaluations.
- **Compléter pour ton projet** : chemins réels, modules de permissions, codes d'erreur… dans ton
  `GEMINI.md`, sans modifier les standards. Une règle à faire évoluer : merge request sur le dépôt du kit.

## 7. Garde-fous

- **Plan Mode** : la lecture seule est garantie par Gemini CLI lui-même ; seules les écritures d'un plan
  approuvé passent.
- **Politique `policies/kit-pad.toml`** : en Plan Mode, les lectures git (`git status`, `git diff`,
  `git log`…) et les agents `relecteur` et `verificateur-us` demandent confirmation au lieu d'être
  bloqués. C'est une aide : si une lecture reste refusée, Gemini te donne la commande à lancer.
- **Pas de mode YOLO avec le kit** : aucune de ces garanties n'y tient.


| Hook | Bloque |
|---|---|
| `pad-protect-files` | l'écriture d'un fichier protégé et la modification d'une migration Alembic existante |
| `pad-guard-git-push` | `git push --force` sans `--force-with-lease`, un push vers une branche partagée, `--no-verify` |

- **Listes par défaut** : fichiers du kit, `settings.json` et listes protégées ; branches `main`,
  `master`, `develop`.
- **Ajouts pour un repo** : un motif par ligne dans `<repo>\.gemini\protected-files.txt` (ex.
  `**/tests/conftest.py`), une branche par ligne dans `<repo>\.gemini\protected-branches.txt`.
- **Désactiver ponctuellement** : `/hooks disable <nom>`, puis `/hooks enable <nom>`.
- **Tester les garde-fous** (après une modification du kit) : `python hooks\test_hooks.py` dans le clone.

## 8. Mettre à jour le kit
```powershell
git -C "$env:USERPROFILE\.gemini\extensions\kit-pad" pull
```
Puis relance Gemini. Ne modifie jamais le clone : sinon le `pull` entre en conflit.

## 9. Dépannage

| Symptôme | Solution |
|---|---|
| `kit-pad` absent de `/extensions list` | Vérifie `%USERPROFILE%\.gemini\extensions\kit-pad\gemini-extension.json`, puis relance Gemini |
| Hook en erreur, `python` introuvable ou qui ouvre le Microsoft Store | Installe Python 3 ou ajoute-le au PATH ; désactive l'alias « python.exe » (Paramètres → Applications → Alias d'exécution) |
| Standards, US ou agents qui ne lisent pas les fichiers | Chemin absent de `context.includeDirectories` (sections 2 et 3) ; en dépannage : `/directory add <dossier>` |
| Gemini demande les standards, la racine des US ou la branche cible | Bloc « Kit PAD » absent ou incomplet dans le `GEMINI.md` du repo (section 3) |
| Skills ou contexte du repo absents | Accepte la confiance du dossier, puis `/memory reload` et `/skills reload` |
| Un hook bloque une action légitime | `/hooks disable <nom>` le temps de l'action, ou ajuste la liste du repo |
| Conflit au `git pull` du kit | Le clone a été modifié : `git -C "$env:USERPROFILE\.gemini\extensions\kit-pad" status`, puis la même commande avec `restore .`, et recommence |
| `settings.json` refusé au démarrage | JSON invalide (virgule en trop, commentaire) : corrige la ligne indiquée |
| Le mode Plan n'apparaît pas | Mets Gemini CLI à jour, ou demande si l'entreprise l'a désactivé ; en attendant, Gemini attend « plan approuvé » |
| Gemini a modifié un fichier sans plan | Vérifie le mode affiché (YOLO, ou Default après un plan réalisé) ; repasse en Plan avec `Shift+Tab` |
| Une commande git ou un agent est refusé en Plan Mode | Confirme la demande, ou lance la commande indiquée et colle la sortie |
| Le plan approuvé a disparu | Les plans de Gemini CLI sont purgés après 30 jours ; le cadrage enregistré dans `spec` fait foi |
