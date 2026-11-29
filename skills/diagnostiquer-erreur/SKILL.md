---
name: diagnostiquer-erreur
description: >-
  [Skill] Diagnostiquer une erreur déjà survenue dans le back ou le front d'un projet : traceback, stack
  trace, test en échec (pytest, jest…), build en échec (ng build, tsc…), erreur HTTP 500/403/404/409/422,
  erreur de compilation, erreur de migration ou de base de données. À utiliser pour "erreur",
  "ça plante", "traceback", "stack trace", "test qui échoue", "pytest failed", "ng build failed",
  "error", "exception", "bug". Pas pour écrire de nouveaux tests.
---

# Diagnostiquer une erreur

## Quand l'utiliser
- L'utilisateur colle une sortie d'erreur, un traceback, une sortie de tests ou de build en échec.
- Pour écrire ou compléter des tests sans erreur à analyser : skill `tests-pytest`.

## Procédure
1. **Lis la sortie en entier.** Pars de la **dernière** cause (bas du traceback Python, première
   erreur réelle d'un build Angular, résumé `FAILED` de pytest puis le détail du test).
2. **Classe l'erreur** dans une catégorie :
   - **code** : bug introduit ou existant ;
   - **données** : base locale incohérente, migration non jouée, séquence désynchronisée ;
   - **environnement** : serveur pas redémarré, `.env`, stratégie PowerShell, dépendance ;
   - **test obsolète** : le test encode une ancienne règle métier.
3. **Compare aux erreurs connues du projet** : rubrique « Erreurs connues » du bloc « Kit PAD » du
   `GEMINI.md` du repo ; la plupart des erreurs récurrentes du projet y sont.
4. **Formule une hypothèse et vérifie-la dans le code** avant de corriger (lis le fichier, cherche
   les usages avec `grep_search`). Il manque un fichier : demande-le.
5. **Propose le correctif minimal** (bloc avant / après) et la **commande de vérification**.
6. **Lance la vérification si tu peux** (commande de test ou de build du bloc « Kit PAD ») et rapporte
   le résultat exact. Sinon, écris « non vérifié » et donne la commande.

## Règles
- En Plan Mode : soumets le correctif comme plan (`exit_plan_mode`) et n'écris qu'après l'approbation dans la
  fenêtre. Ne demande jamais de quitter le Plan Mode pour aller plus vite.
- Ne corrige pas à l'aveugle : une hypothèse non vérifiée est présentée comme hypothèse.
- Test en échec après un changement de règle : dis explicitement s'il s'agit d'une régression ou
  d'un test obsolète, et corrige le bon côté (le code ou le test).
- Correctif minimal : ne refais pas le fichier.
- Ne modifie pas les fichiers protégés du projet (listés dans son contexte) sans accord explicite,
  même si l'erreur y apparaît.
- Erreur de schéma de base (« la colonne n'existe pas ») : regarde d'abord l'état des migrations,
  ne recrée pas les tables à la main.
- Erreur qui persiste après correction : pense au serveur pas redémarré avant de chercher plus loin.

## Pièges connus
- Lire seulement la première ligne du traceback : la cause réelle est en bas.
- Corriger le symptôme dans le front alors que la cause est dans le back (ou l'inverse).
- 404 sur une route existante : ordre de déclaration des routes, ou serveur pas redémarré.
- Test qui passe seul et échoue en suite complète : état partagé entre tests.
- Ids arbitraires (`42`, `999`) dans un test avec clés étrangères actives.
- Fichier resté dans une ancienne version après un retour arrière : `git checkout <branche> -- <fichier>`.

## Ce qu'il faut rendre
```
**Cause** : une phrase (catégorie : code / données / environnement / test obsolète)
**Preuve** : fichier:ligne ou extrait de sortie qui le montre
**Correctif** : bloc avant / après
**Vérification** : commande + résultat obtenu, ou « non vérifié » + commande à lancer
```
Si plusieurs erreurs indépendantes : une section par erreur, la plus en amont d'abord.

## Fichiers de référence
- Rubrique « Erreurs connues » du bloc « Kit PAD » (`GEMINI.md` du repo) : lis-la dès l'étape 3, à
  chaque diagnostic. Erreur absente qui risque de revenir : propose à la fin la ligne à y ajouter
  (« message exact » → cause → solution).

## Exemple de rendu
**Cause** : la route `/{id}` est déclarée avant `/bulk` (catégorie : code).
**Preuve** : `api/commande.py:40` déclare `/{id}`, `api/commande.py:85` déclare `/bulk`.
**Correctif** : déplacer le bloc `@router.delete("/bulk")` au-dessus de `@router.delete("/{id}")`.
**Vérification** : non vérifié — lance le test ciblé (`pytest -k bulk`) puis redémarre le serveur.
