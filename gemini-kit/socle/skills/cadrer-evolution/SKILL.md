---
name: cadrer-evolution
description: >-
  Cadrer une nouvelle fonctionnalité, une user story (US), une évolution ou une spécification
  AVANT d'écrire du code : analyse de l'existant, fichiers impactés, effets de bord, questions,
  plan par étapes. À utiliser pour "nouvelle fonctionnalité", "user story", "US", "évolution",
  "je souhaite ajouter", "spécification", "critères d'acceptation", "Gherkin", "feature request",
  "new feature", "acceptance criteria".
---

# Cadrer une évolution

## Quand l'utiliser
- L'utilisateur décrit une nouvelle fonctionnalité, colle une US ou demande une évolution non triviale.
- Pas pour une correction simple et claire : dans ce cas, agis directement.

## Procédure
1. **Reformule l'objectif** en 2-3 phrases : qui, quoi, pourquoi. Si tu n'es pas sûr, dis-le.
2. **Lis le code concerné** (back et front) avant toute proposition. Il te manque un fichier :
   demande-le plutôt que deviner.
3. **Décris l'existant** : comment ça marche aujourd'hui (route, service, store, composant), en
   quelques puces simples.
4. **Liste les impacts** :
   - fichiers back à modifier ou créer (modèle, schéma, service, route, migration, tests) ;
   - fichiers front à modifier ou créer (modèle, service, store, composant, route) ;
   - effets de bord (autres écrans ou routes qui utilisent le même code, droits, données existantes) ;
   - fichiers partagés sensibles touchés : signale-les, ils demandent un accord.
5. **Écris les règles métier explicites**, numérotées `RG-01`, `RG-02`… Vérifie-les contre
   les règles métier du contexte projet et contre le code ; signale toute contradiction.
6. **Liste les ambiguïtés et questions ouvertes**, numérotées, chacune avec ta proposition par défaut.
7. **Propose un plan par étapes** : back d'abord (modèle → migration → schéma → service → route →
   tests), puis front (modèle → service → store → composant). Chaque étape doit être vérifiable.
8. **Arrête-toi.** N'écris aucun code avant que l'utilisateur ait répondu aux questions et validé le plan.

## Règles
- La logique métier va dans le back. Ne la duplique pas dans le front ; si c'est inévitable,
  prévois un fichier JSON de cas partagé lu par les tests des deux côtés.
- Vrai choix de conception : 2 ou 3 options maximum, ce que chacune implique, une recommandation.
  Quand l'utilisateur tranche, applique exactement son choix.
- Toute supposition (nom de champ, valeur d'enum, signature) est écrite « Hypothèse à vérifier ».
- Préfère des ajouts non invasifs (nouvelle méthode, paramètre nommé optionnel) à la modification
  d'une méthode utilisée ailleurs.
- Les droits se décident côté back (fonction de permission dédiée) ; le front masque seulement les
  entrées non autorisées.

## Pièges connus
- Oublier les « pièges fréquents » listés dans le contexte du projet : relis-les à chaque cadrage.
- Oublier les droits : qui peut faire quoi, selon quel statut, et ce que voit un utilisateur refusé.
- Oublier les données existantes : une nouvelle colonne obligatoire, un renommage, une règle plus
  stricte s'appliquent aussi aux lignes déjà en base (migration, valeur par défaut, reprise).
- Oublier les écrans ou routes qui réutilisent le code modifié (cherche les usages).
- Oublier les conversions d'unités ou de formats entre base, API et écran.

## Ce qu'il faut rendre
```
## Objectif
## Existant
## Impacts
### Back
### Front
### Effets de bord
## Règles de gestion (RG-01…)
## Questions ouvertes (avec proposition par défaut)
## Plan par étapes
```
Termine par : « Je n'écris pas de code avant ta validation. »

## Fichiers de référence
- `references/modele-us.md` : lis-le quand l'utilisateur demande une US consolidée, des critères
  d'acceptation ou du Gherkin, ou quand il faut rédiger la spécification finale.
