---
name: standards-back
description: >-
  [Skill] Standards techniques du back Python (FastAPI, SQLAlchemy, Pydantic, Alembic, pytest) : arborescence,
  modèles, schémas, services, routes, permissions, contrat d'erreur, migrations, tests. À activer AVANT
  d'écrire, modifier, évaluer ou relire du code back : "route", "endpoint", "API", "service", "modèle",
  "table", "schéma", "Pydantic", "SQLAlchemy", "migration", "Alembic", "test", "pytest", "back".
---

# Standards techniques — Back (FastAPI, SQLAlchemy, Pydantic, Alembic, pytest)

<!-- Skill de l'extension : générique à la stack. Ce qui est propre à un projet (chemins réels, noms des
     modules de permissions, fichiers à ne pas toucher, codes d'erreur) va dans le contexte du projet (`GEMINI.md` du repo). -->

## Mode d'emploi
- Active ce skill **avant d'écrire, de modifier, d'évaluer ou de relire du code back**, une fois par
  session : le bloc « Kit PAD » du `GEMINI.md` du repo déclare `Standards techniques : back`.
- Ordre de priorité : **contexte du projet** (bloc « Kit PAD » et `GEMINI.md` du repo) > **code existant du module** > **ces standards** > règles
  générales. Si un standard contredit le code en place, suis le code existant pour rester cohérent et
  **signale l'écart** ; ne « corrige » pas l'existant sans qu'on te le demande.
- Nouveau code : applique ces standards. Code existant : respecte son style (voir B-27).
- Pour citer une règle (relecture, évaluation, cadrage) : son identifiant, ex. « Règle : B-29 ».
- Placement d'un nouveau fichier (cadrage, plan) : section 1 ; ordre de développement d'une évolution :
  modèle → migration → schéma → service → permissions → route → tests.

## 1. Arborescence
- **B-01** Couches : `models/` (tables SQLAlchemy), `schemas/` (Pydantic), `services/` (logique et accès
  aux données), `api/` (routes), `api/deps.py` (injection des services et de l'utilisateur), `utils/`
  (permissions, mapping), `alembic/versions/`. Un module métier peut porter sa propre arborescence
  complète (`<module>/{models,schemas,services,api,utils}`) : place le nouveau code dans son module.
- **B-02** Un fichier par entité dans chaque couche, au singulier et en snake_case (`commande.py`) ;
  ré-exporte dans le `__init__.py` du package et dans `__all__`, comme les voisins.
- **B-03** Imports absolus depuis le package (`<package>.<module>.services.commande`) ; vérifie le
  singulier/pluriel du module importé (cause fréquente de `ModuleNotFoundError`).

## 2. Modèles SQLAlchemy
- **B-04** Classe `<Entite>TBL` qui hérite de la base commune du projet (elle fournit `id` et
  `date_modification`) ; `__tablename__` obligatoire, en snake_case.
- **B-05** Clé étrangère : contrainte nommée `fk_<table>_<cible>` (unique dans la table), `ondelete`
  explicite (`CASCADE` pour un enfant, `SET NULL` pour une référence à un utilisateur), `index=True`,
  `nullable` explicite.
- **B-06** Valeur par défaut doublée : `default=` (Python) et `server_default=` (base). Texte libre en
  `Text`, texte borné en `String(n)`.
- **B-07** Index et contraintes dans `__table_args__` (un tuple : **virgule finale** obligatoire), nommés
  (`ck_<table>_<champ>`, `<table>_<champ>_unique`). Tout index ou contrainte déclaré dans le modèle a sa
  migration : le déclarer dans le modèle ne modifie pas une table existante.
- **B-08** Relations déclarées des deux côtés avec `back_populates` ; enfants possédés :
  `cascade="all, delete-orphan", passive_deletes=True` ; `foreign_keys=` si plusieurs chemins existent.

## 3. Schémas Pydantic
- **B-09** Par entité : `Xxx` (lecture, `model_config = ConfigDict(from_attributes=True)`), `XxxCreate`,
  `XxxUpdate` (champs optionnels) ; relations exposées par des schémas `XxxNested`.
- **B-10** Champ nullable ou calculé après coup (indicateur pas encore calculé) : `Optional[T] = None`,
  sinon la liste plante dès qu'une ligne est incomplète. Validation croisée par `model_validator`.
- **B-11** Liste paginée : `PaginatedResponse[Xxx]`.

## 4. Services
- **B-12** `<Entite>Service` qui hérite de la classe de base du projet, avec `model_class`. Un
  `__init__` redéfini appelle `super().__init__(*args, **kwargs)` (sinon des attributs de la base, dont
  le logger, manquent) et crée un logger d'instance.
- **B-13** Réutilise les méthodes de la base (`get`, `list`, `get_by_field`, `_create_entity`,
  `update_single_record`, `delete`, `paginate_query`) avant d'écrire une requête. `get_by_field` fait
  une égalité stricte : charger par une liste d'ids passe par `.in_(ids)`.
- **B-14** `create` avec des paramètres nommés explicites ; la route appelle
  `service.create(**payload.model_dump())`.
- **B-15** Transactions : pas de commit maison dispersé. Une opération multi-entités (duplication,
  création composite, traitement de masse) = **une seule transaction**, annulée entièrement en cas d'erreur.
- **B-16** Lecture avec relations : méthodes `*_with_relations` en `joinedload` (pas de requête par ligne).
- **B-17** Pagination et tri : `paginate_query` avec une liste blanche `ALLOWED_SORT_KEYS_<ENTITE>` ;
  filtres simples par dictionnaire `{champ: valeur}` (ignorés si `None`), recherche texte en `ilike`.
- **B-18** Aucune exception avalée : `logger.exception(...)` puis `raise`. Un `try/except` qui renvoie
  `None` transforme l'erreur réelle en erreur de validation incompréhensible.
- **B-19** Service partagé avec d'autres équipes : ajout non invasif (nouvelle méthode, paramètre nommé
  optionnel) ; réutilise un helper existant plutôt que de le recopier ; toute duplication restante est
  signalée par un commentaire au-dessus des deux méthodes.
- **B-20** Les contrôles qui dépendent de l'utilisateur (rôle, périmètre) restent dans la route ou le
  module de permissions, pas dans le service. Seule exception admise : le **404** (`get_or_404`,
  `update_single_record` surchargé) peut être levé dans le service, comme le fait le patron existant.
  Tout autre refus passe par les permissions ou une exception métier (B-32).

## 5. Routes
- **B-21** `APIRouter(prefix="/api/<ressource>", tags=[...], dependencies=[Depends(get_current_user)])` ;
  un router par ressource, enregistré dans l'agrégateur des routers.
- **B-22** Handlers `list_`, `get_`, `create_`, `update_`, `delete_`, et un nom d'action pour les routes
  spécifiques (`dupliquer_`, `changer_statut_`) ; `response_model` et `status_code` explicites (201
  création, 204 suppression) ; docstring d'une ligne.
- **B-23** Services injectés par `Depends(get_<entite>_service)`, déclarés dans `api/deps.py` ;
  utilisateur par `current_user: <User> = Depends(get_current_user)`. **L'auteur d'une action vient du
  token, jamais du payload.**
- **B-24** Paramètres validés : `page: int = Query(0, ge=0)`, `size: int = Query(10, ge=1, le=100)`,
  `sort_dir: str = Query("asc", pattern="^(asc|desc)$")`.
- **B-25** Routes fixes (`/bulk`, `/noms`) déclarées **avant** les routes paramétrées (`/{id}`), sinon
  FastAPI tente de convertir `bulk` en entier.
- **B-26** Route fine : validation, permissions, délégation au service, conversion des erreurs métier.
  **Aucune écriture dans un GET** : un état dérivé se calcule à la lecture ; une confirmation passe par
  un PATCH ou un POST.
- **B-27** Sérialisation : **nouveau code** → `Xxx.model_validate(record)` (avec `from_attributes`) ;
  **fichier existant** qui utilise un mapper (`create_record_mapper(fields=[...])`) → garde le mapper.

## 6. Permissions et erreurs
- **B-28** Permissions centralisées dans un module dédié (`authorize_read`, `authorize_write`, fonction
  qui renvoie la raison du refus). Une action sensible a **sa propre fonction** (ex.
  `authorize_reouverture`) plutôt que d'élargir une fonction existante. Un cas particulier passe par un
  **paramètre nommé explicite** (`suppression=True`), jamais par la lecture d'un libellé. Ce module est
  sensible : demande avant de le modifier.
- **B-29** Contrôle de lecture **avant** tout contrôle d'état : un utilisateur hors périmètre doit
  recevoir 403, pas 409 (sinon il apprend que la donnée existe).
- **B-30** Le périmètre (territoire, propriétaire) est imposé côté serveur, dans les listes comme dans le
  détail ; un filtre envoyé par le client ne l'élargit jamais.
- **B-31** Codes HTTP : 404 introuvable, 403 droit ou périmètre, 409 conflit d'état ou d'unicité, 422
  donnée invalide.
- **B-32** Erreur métier : exception Python dédiée, convertie par **une** fonction partagée en
  `HTTPException` avec `detail = {"code": "...", "message": "..."}`. Ce format est un **contrat avec le
  front** : identique dans toutes les routes qui lèvent cette erreur.
  ```python
  class NomDupliqueError(Exception): ...

  def _nom_duplique_to_http(err: NomDupliqueError) -> HTTPException:
      return HTTPException(
          status_code=409,
          detail={"code": "XXX_NOM_DUPLIQUE", "message": str(err)},
      )
  ```
- **B-33** Violation d'intégrité : identifie la contrainte par son nom (`err.orig.diag.constraint_name`,
  repli sur le message), journalise l'erreur complète, renvoie un message générique sans SQL.
- **B-34** Opération de masse : résultat détaillé par id (traités, introuvables, non autorisés).
- **B-35** Enum reçu en chaîne ou en enum : `MonEnum(valeur)` dans un `try/except (ValueError, TypeError)`
  → 403 ou 422 selon le sens.

## 7. Audit et effets transverses
- **B-36** Estampillage automatique (date et auteur de modification) par un listener : utilisateur
  courant lu d'abord dans la `ContextVar`, puis dans `session.info` ; la modification d'un enfant
  estampille aussi sa racine (table de correspondance enfant → parent). Le listener est importé **une
  seule fois**, à l'initialisation de l'application (jamais dans un fichier de test).

## 8. Migrations Alembic
- **B-37** « La colonne X n'existe pas » = migration manquante ou non jouée : `alembic current` /
  `history`, puis `upgrade head`. Ne recrée pas les tables une par une à la main.
- **B-38** L'autogénération ne voit ni une contrainte `CHECK` ajoutée à une table existante, ni un
  **renommage** (traduit en suppression + ajout = **perte de données**). Ces cas s'écrivent à la main :
  ```python
  def upgrade():
      op.alter_column("ma_table", "ancien_nom", new_column_name="nouveau_nom")

  def downgrade():
      op.alter_column("ma_table", "nouveau_nom", new_column_name="ancien_nom")
  ```
- **B-39** Relis chaque migration générée et retire ce qui ne concerne pas l'évolution ; contrôle le SQL
  (`alembic upgrade head --sql`) ; teste `downgrade -1` puis `upgrade head` en local.
- **B-40** Ne modifie jamais une migration déjà jouée sur un environnement partagé : crée-en une
  nouvelle. Au déploiement, `upgrade head` avant de démarrer le nouveau back.
- **B-41** Colonne obligatoire ajoutée sur une table remplie : nullable → remplissage → `NOT NULL`.

## 9. Tests pytest
- **B-42** Un fichier par service ou sujet : `tests/<module>/services/test_<entite>.py` (+
  `test_permissions.py`). Nouveaux tests ajoutés à la fin, dans le style du fichier.
- **B-43** Fixture du service dans le fichier (`<entite>_service(db_session)`) ; fixture de graphe de
  données (`setup_full_graph`) qui renvoie un dictionnaire nommé ; fixtures partagées du `conftest` réutilisées.
- **B-44** Sections commentées (`# ---- Get tests ----`) ; noms `test_<action>_<cas>_<resultat>` ;
  docstring d'une ligne si le cas n'est pas évident.
- **B-45** Matrice de droits par `pytest.mark.parametrize` avec des `ids` lisibles ; utilisateurs et
  entités factices en `SimpleNamespace` pour tester les permissions sans base :
  ```python
  @pytest.mark.parametrize(
      "role, suppression, autorise",
      [(Role.ADMIN, False, True), (Role.SUPER_USER, False, False), (Role.CREATEUR, True, False)],
      ids=["admin-modifie", "super-user-modifie", "createur-supprime"],
  )
  def test_entite_terminee(role, suppression, autorise):
      raison = get_write_denial_reason(_user(role), _entite(TERMINEE), suppression=suppression)
      assert (raison is None) is autorise
  ```
- **B-46** Collaborateurs doublés par un petit objet factice (méthode sans effet) ; paramètres fixes
  factorisés dans une constante (`_KWARGS = {...}`).
- **B-47** Clés étrangères actives : ids **existants** tirés des fixtures, jamais `42` ou `999`.
- **B-48** `conftest` non modifiable et isolation nécessaire : moteur dédié dans le fichier de test
  (`create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)`),
  hypothèses annoncées (métadonnées partagées, clés étrangères).
- **B-49** Assertions sur les **codes HTTP** et le `detail` attendu ; test anti-N+1 par listener
  d'événement qui compte les requêtes ; tests de route via `TestClient` quand le contrat JSON change.
- **B-50** Règle dupliquée front/back : fichier JSON de cas partagé, lu par les deux suites.
- **B-51** Après un changement de règle : mets à jour les tests qui encodent l'ancienne règle et dis-le.
  Lance `<commande de test du projet> <fichier>` et rapporte le nombre exact de tests passés ; si tu n'as
  pu que compiler (`py_compile`), dis-le.

## Grille d'évaluation (pour `/evaluer` et le relecteur)
| Type de fichier | Règles à vérifier |
|---|---|
| Modèle | B-02 à B-08 |
| Migration | B-07, B-37 à B-41 |
| Schéma | B-02, B-09 à B-11 |
| Service | B-12 à B-20, B-36 |
| Route | B-21 à B-35 |
| Module de permissions | B-28 à B-31 |
| Test | B-42 à B-51 |
