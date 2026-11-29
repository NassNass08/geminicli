---
name: standards-front
description: >-
  [Skill] Standards techniques du front Angular (standalone, signals) : arborescence core / features / shared,
  modèles, services API, stores, composants de page et réutilisables, formulaires, templates, SCSS,
  accessibilité. À activer AVANT d'écrire, modifier, évaluer ou relire du code front : "composant",
  "component", "store", "service Angular", "modèle TypeScript", "template", "formulaire", "SCSS",
  "page", "écran", "Angular", "front".
---

# Standards techniques — Front (Angular standalone, signals)

<!-- Skill de l'extension : générique à la stack. Ce qui est propre à un projet (chemins réels, noms de
     services, codes d'erreur, politique de tests) va dans le contexte du projet (`GEMINI.md` du repo). -->

## Mode d'emploi
- Active ce skill **avant d'écrire, de modifier, d'évaluer ou de relire du code front**, une fois par
  session : le bloc « Kit PAD » du `GEMINI.md` du repo déclare `Standards techniques : front`.
- Ordre de priorité : **contexte du projet** (bloc « Kit PAD » et `GEMINI.md` du repo) > **code existant du module** > **ces standards** > règles
  générales. Si un standard contredit le code en place, suis le code existant pour rester cohérent et
  **signale l'écart** ; ne « corrige » pas l'existant sans qu'on te le demande.
- Nouveau code : applique ces standards. Code existant : respecte son style (voir F-60).
- Pour citer une règle (relecture, évaluation, cadrage) : son identifiant, ex. « Règle : F-22 ».
- Placement d'un nouveau fichier (cadrage, plan) : sections 1 et 6.

## 1. Arborescence et couches
- **F-01** Trois couches : `core/` (models, services API, stores, guards, interceptors), `features/`
  (pages), `shared/` (composants d'affichage réutilisables, directives, pipes, enums).
- **F-02** Sens des dépendances : `features` → `core` + `shared` ; `shared` → `core/models` uniquement.
  Un composant de `shared/` n'importe jamais un store, un service ni une feature.
- **F-03** Un module métier peut reproduire `core/` et `features/` en interne
  (`<module>/core/{models,services,stores,guards}`, `<module>/features/<page>/`) : place le nouveau code
  dans le module concerné, selon sa structure existante.
- **F-04** Un composant = un dossier `<nom>/` avec `.ts`, `.html`, `.scss`. Sous-composant propre à une
  page : dans le dossier de la page (`<page>/<sous-composant>/`) ; utilisé par plusieurs pages : `shared/ui/`.
- **F-05** Fichiers en kebab-case : `<nom>.component.ts`, `<domaine>.model.ts`, `<domaine>-api.service.ts`
  (ou `<domaine>.service.ts`), `<domaine>.store.ts`, `<domaine>.guard.ts`. Singulier ou pluriel
  (`.store.ts` / `.stores.ts`) : **reprends la forme du module où tu écris**, ne mélange jamais dans un module.
- **F-06** Routes : `loadComponent` (chargement différé), `data: { mode }` pour le mode d'écran, `title`
  renseigné ; routes fixes (`new`, `:id/edition`) déclarées avant `:id`.

## 2. Modèles (`core/models`)
- **F-07** Une interface par entité, champs en **snake_case identiques à l'API**. Ids de relation
  obligatoires ; objets liés optionnels, hydratés par le store (`territoire?: Territoire`).
- **F-08** Un type par payload (`XxxCreatePayload`, `XxxPayload` partiel) et par réponse particulière
  (`XxxBulkDeleteResult`). Jamais de `any`.
- **F-09** Valeurs fixes partagées (statuts, espaces, modes) exportées une seule fois (modèle, ou enum de
  `shared/` comme `FormMode`) ; les listes affichées en sont **dérivées**, jamais réécrites en dur.
- **F-10** Nullabilité explicite (`number | null`, `?`). Aucune valeur factice : un objet `{ id: 0 }`
  passe `Validators.required` et part au back comme une vraie valeur. Utilise `undefined` / `null`.
- **F-11** Petits helpers purs liés à l'entité (libellé d'un statut) autorisés dans le fichier modèle.

## 3. Services API (`core/services`)
- **F-12** `@Injectable({ providedIn: 'root' })`, `private http = inject(HttpClient)`, URL de base
  injectée (token d'injection typé si le projet en a un). Service **sans état** : ni signal, ni toast,
  ni logique métier.
- **F-13** Une méthode par endpoint, `Observable<T>` typé, nom verbe + entité (`getXxxById`, `createXxx`,
  `updateStatutXxx`, `duplicateXxx`). Paramètres via `HttpParams` (`append` pour une liste) ;
  pagination via le helper commun du projet.
- **F-14** Paramètres de requête et champs de payload en snake_case, exactement comme le back
  (`id_territoire`, `id_sous_secteur`). Doute : vérifie dans l'onglet Réseau du navigateur.
- **F-15** Service volumineux : bannières `// ====` par ressource.

## 4. Stores (`core/stores`)
- **F-16** `@Injectable({ providedIn: 'root' })` + commentaire d'en-tête qui décrit le rôle du store.
- **F-17** Bannières dans l'ordre : Injection des services / Signaux — état / Signaux — computed /
  Méthodes locales / Méthodes API.
- **F-18** Signal privé `_x` + `readonly x = this._x.asReadonly()` : seul le store écrit son état.
- **F-19** États de chargement réactifs et séparés : `isLoading` (lecture), `isSaving` (écriture).
- **F-20** Méthodes locales (`addLocal`, `updateLocal`, `removeLocal`, `setAll`) : état seulement, sans réseau.
- **F-21** Méthode API :
  ```ts
  async updateXxx(id: number, payload: XxxPayload): Promise<boolean> {
    this._isSaving.set(true);
    try {
      const saved = await firstValueFrom(this.api.updateXxx(id, payload));
      this.updateLocal(saved);
      this.toast.show('Modification enregistrée', 'success');
      return true;
    } catch (err) {
      console.error('[XxxStore] updateXxx', err);
      this.toast.show(extractApiError(err), 'error');
      return false;
    } finally {
      this._isSaving.set(false);
    }
  }
  ```
- **F-22** Message d'erreur ciblé sur le **code** renvoyé par le back (`detail.code`), sinon message
  générique. Les comptes affichés viennent de la **réponse** (`resultat.deleted_ids.length`), pas de la requête.
- **F-23** Immutabilité (`[...arr]`, spread, `structuredClone` pour garder un état d'origine) ;
  `const` / `let` (jamais `var`) ; méthodes en camelCase.
- **F-24** `providedIn: 'root'` conserve l'état d'une page à l'autre : prévois un `reset()` explicite
  appelé au bon moment, et ne recharge que si le contexte (ex. l'entité parente) change réellement.
- **F-25** Conversion d'unités **une seule fois**, à la frontière API, dans le store (ex. pourcentage
  affiché / décimal stocké : ×100 au chargement, ÷100 à l'envoi). Jamais dans un template ni un composant.
- **F-26** Requêtes qui peuvent se croiser (GET puis PATCH) : compteur de séquence partagé, seule la
  réponse de la dernière requête est appliquée ; incrémente-le aussi au reset. Le flag de chargement ne
  dépend pas du compteur (sinon il peut rester bloqué).
- **F-27** Traitement long : verrou anti double exécution, libéré dans `finally`. Pas de `ngOnInit` ni
  d'autre hook de cycle de vie dans un store : il ne s'exécute jamais.

## 5. Composants de page (`features/`)
- **F-28** Standalone, imports explicites, sélecteur préfixé `app-`, `templateUrl` / `styleUrl`.
- **F-29** Bannières dans l'ordre : Injections / Formulaire / Signaux — route / Signaux — store /
  Computed / Cycle de vie / Handlers / Utilitaires privés. Injections `private readonly x = inject(X)` ;
  n'expose en public que ce que le template utilise.
- **F-30** Un seul composant pour créer, modifier et consulter une entité : mode lu dans
  `route.data.mode` (enum `FormMode`), computed `isCreateMode` / `isEditMode` / `isViewMode`, titre
  calculé, formulaire désactivé en consultation.
- **F-31** `implements OnInit` / `OnDestroy` dès qu'un hook est utilisé (sans l'interface, une faute de
  frappe `ngOnInt` passe sans erreur et le hook ne s'exécute pas) ; abonnements nettoyés (`ngOnDestroy`
  ou `takeUntilDestroyed`).
- **F-32** État dérivé en `computed`. `effect` réservé aux effets de bord (ex. fil d'Ariane qui dépend de
  données asynchrones) ; pas d'écriture de signal dans un `effect` si un `computed` suffit ; pas
  d'`allowSignalWrites` (déprécié).
- **F-33** Réutilise les services transverses du projet : confirmation, notifications, fil d'Ariane.
  Fil d'Ariane statique : dans `ngOnInit` ; dépendant de données : dans un `effect`.
- **F-34** Droits d'interface : fonctions pures `canXxx(user, entite, contexte)` dans le guard ou le
  fichier de permissions du module, exposées par des computed dédiés (un droit = un computed, ex.
  `canEditActions` distinct de `canDelete`). Entrée de menu non autorisée : **masquée**. Le back reste
  la vraie barrière.
- **F-35** Après une action qui modifie des données dépendantes : émets un `output` (`xxxChanged`) et
  recharge ce qui en dépend.
- **F-36** Navigation relative (`relativeTo`). Un contexte d'origine (ex. l'espace d'où vient
  l'utilisateur) est mémorisé dans le store plutôt que propagé dans chaque URL.
- **F-37** Modifications non enregistrées : guard `canDeactivate` sur la route, écoute de
  `beforeunload`, et `form.markAsPristine()` après un enregistrement réussi, **avant** de naviguer.

## 6. Composants réutilisables (`shared/ui/`)
- **F-38** Composant d'affichage : n'injecte ni store ni service ; il reçoit des entrées et émet des sorties.
- **F-39** Avant d'en créer un, cherche dans `shared/ui/` (table, boutons d'action, en-tête de page,
  barres de navigation, liste déroulante avec recherche, dialogues). Besoin proche : **étends**
  l'existant par une entrée optionnelle plutôt que de dupliquer.
- **F-40** Toute nouvelle entrée a une valeur par défaut qui **conserve le comportement des usages
  existants** (`stickyFirstColumn = false`). Deux options indépendantes ne sont jamais couplées
  (défilement horizontal ≠ colonne figée).
- **F-41** Composant générique typé (`TableComponent<T>`, `TableColumn<T>`), configuré par données
  (`label`, `key`, `sortKey`, `sortable`, `template`).

## 7. Formulaires
- **F-42** Formulaires réactifs (`fb.group`) ; listes déroulantes initialisées à `null as number | null` ;
  validateurs sur le contrôle ; `toSignal(form.valueChanges)` pour alimenter les computed.
- **F-43** Lis le formulaire par `getRawValue()` (inclut les champs désactivés).
- **F-44** Règle de blocage dans un computed (`canAdvance`, `canSave`). Bouton désactivé : affiche la
  raison sous le champ (classe d'erreur + message), sinon l'utilisateur ne sait pas pourquoi.
- **F-45** Liste déroulante obligatoire : l'option vide `-` est `disabled hidden` (placeholder non sélectionnable).
- **F-46** En modification, n'envoie que les champs modifiés (contrôles `dirty`) quand le back l'attend.

## 8. Templates et affichage
- **F-47** Pas de logique dans le template : passe par un computed ou une méthode. Aucune conversion
  d'unité dans le template.
- **F-48** Importe `RouterLink` dans le composant qui l'utilise ; aucun binding sur une propriété
  inexistante d'un élément natif (NG8002) ; ternaires parenthésés ; pas de `?.` sur un type non nullable (NG8107).
- **F-49** Nombres via `Intl.NumberFormat('fr-FR')` avec un nombre de décimales adapté (une fraction
  affichée sans décimale paraît nulle) ; dates `JJ/MM/AAAA à HHhMM` ; « UTC » affiché seulement si
  formaté avec `timeZone: 'UTC'`.
- **F-50** Tri : `a.localeCompare(b, 'fr', { sensitivity: 'base' })` ; tri local réservé aux colonnes
  calculées que l'API ne sait pas trier (neutralise la clé avant l'appel) ; valeurs nulles en fin de liste.

## 9. Styles
- **F-51** SCSS par composant. Couleurs en variables déclarées en tête du fichier, avec repli sur les
  variables du thème (`$white: var(--theme-white, #ffffff)`) ; aucune couleur en dur ailleurs.
- **F-52** Gagne en spécificité (`td.col-x`) plutôt que d'utiliser `!important` ; `::ng-deep` uniquement sous `:host`.

## 10. Accessibilité (RGAA)
- **F-53** Actions en `<button type="button">` natifs, jamais de `<li>` ou `<div>` cliquables.
- **F-54** Menu déroulant selon le patron ARIA « Menu Button » : `aria-haspopup="menu"`,
  `aria-expanded`, `role="menu"` / `role="menuitem"`, flèches haut/bas, Échap ferme, focus rendu au déclencheur.
- **F-55** Dialogue : `<dialog>` natif ou piège de focus, focus rendu à l'élément d'origine, Échap
  ferme ; fermeture par le fond seulement si `mousedown` **et** `click` ont lieu sur le fond.
- **F-56** Clic extérieur détecté sur le wrapper du menu (`@ViewChild`), pas sur l'hôte du composant.
- **F-57** Chaque champ a un label lié (`for` / `labelledBy`) ; cases à cocher natives (Tab, Espace).

## 11. Vérification et style du code
- **F-58** `ng build` sans erreur avant de dire « fini » ; tests front selon la politique du projet, à
  défaut un scénario manuel décrit en quelques étapes.
- **F-59** Nullité testée par `!= null` (exclut `null` et `undefined`, garde `0`) ; ni test de vérité,
  ni `!== null` seul.
- **F-60** Choix de syntaxe : **nouveau code** → `input()` / `output()`, `@if` / `@for`,
  `@ViewChild(..., { static: true })` + initialisation dans `ngOnInit` (pas de `setTimeout` dans
  `ngAfterViewInit`) ; **fichier existant** → garde sa syntaxe (`@Input`, `*ngIf`…), ne la migre pas au passage.

## Grille d'évaluation (pour `/evaluer` et le relecteur)
| Type de fichier | Règles à vérifier |
|---|---|
| Modèle | F-05, F-07 à F-11 |
| Service API | F-05, F-12 à F-15 |
| Store | F-05, F-16 à F-27 |
| Composant de page | F-04, F-28 à F-37, F-42 à F-50, F-60 |
| Composant réutilisable | F-38 à F-41, F-47, F-53 à F-57 |
| Template / SCSS | F-47 à F-57 |
| Routes / guards | F-06, F-34, F-37 |
