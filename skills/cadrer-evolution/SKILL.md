---
name: cadrer-evolution
description: >-
  Préparer le développement d'une demande AVANT d'écrire du code : classer la demande (cadrage
  complet, léger ou aucun), challenger la demande face aux US et au code, persister le cadrage, obtenir
  la validation, puis coder étape par étape. À utiliser pour "nouvelle fonctionnalité", "évolution",
  "je souhaite ajouter", "je veux développer", "mettre en place", "implémenter", "cadrer", "cadrage",
  "challenger", "new feature", "implement", "plan this feature".
---

# Cadrer une évolution

## Quand l'utiliser
- L'utilisateur décrit une fonctionnalité ou une évolution, si `cadrage_automatique: activé` et sans
  `#sans-cadrage` ; ou sur `/cadrer` et `#cadrage`, quelle que soit l'option.
- Option ou surcharge qui désactive : dis « Cadrage désactivé, je passe au code. » (le contrôle des
  écarts US reste actif, skill `user-stories`).

## 1. Classer la demande
| Niveau | Quand |
|---|---|
| **Complet** | Nouvelle fonctionnalité ; nouvelle règle métier ; nouvel écran ou endpoint ; migration ; changement de droits ; impact back ET front ; `#cadrage` ; `/cadrer` |
| **Léger** | Évolution limitée d'un existant : un seul repo, quelques fichiers, aucune règle métier nouvelle |
| **Aucun** | Bug à cause claire ; question ; explication ; réponse au relecteur ; livraison ; SQL ponctuel ; style ou texte |
Annonce le niveau en une ligne. En cas de doute : léger, et propose de passer en complet.

## 2. Cadrage léger (10 lignes max)
Compréhension, fichiers touchés, écarts US éventuels, questions bloquantes. Termine par « OK pour que
je code ? » ; un « ok » suffit.

## 3. Cadrage complet
1. **Sources**, dans cet ordre :
   - US : références citées, sinon propose les US probables (skill `user-stories`) ;
   - cadrages existants de la feature (`<feature>/cadrages/`, statut `validé` ou `réalisé`) : ce
     sont des décisions prises ; ne les contredis pas sans le signaler ;
   - règles métier du contexte projet ;
   - code : lis-le avant de proposer ; `git log --oneline origin/<branche cible>..HEAD` ;
   - la session en cours.
2. **Contrôle des écarts** avec les US (skill `user-stories`), sauf `#sans-us` ou option désactivée.
3. **Crée le fichier** à partir de `<racine_specs>/_modeles/cadrage.md` :
   `<racine_specs>/<feature>/cadrages/<AAAA-MM-JJ>-<sujet>.md` (ou `_hors-feature/cadrages/`),
   `statut: en_cours`. Montre le chemin avant d'écrire.
4. **Remplis les 13 sections** : demande, US et écarts, règles, existant, impacts back, impacts front,
   effets de bord, fichiers non possédés, questions (bloquantes / non bloquantes), décisions, plan par
   étapes (`[back]` puis `[front]`, chaque étape vérifiable), tests, hors périmètre. Supposition →
   « Hypothèse à vérifier ».
   Impacts et plan : place chaque nouveau fichier selon la section 1 du standard concerné
   (`standards-back`, `standards-front`, sections 1 et 6) ; étapes back dans l'ordre du « Mode d'emploi »
   de `standards-back` (modèle → migration → schéma → service → permissions → route → tests).
5. Garde-fou actif (`garde_fou_cadrage: activé`) : écris
   `{"statut": "en_cadrage", "cadrage": "<chemin>", "depuis": "<horodatage ISO>"}` dans
   `~/.gemini/pad/etat-cadrage.json`.
6. Pose les questions bloquantes, puis termine par : « Je valide ce cadrage et je passe au code ? »

## 4. Validation et développement
- Seule une validation **du cadrage dans son ensemble** déclenche le code : « validé », « go »,
  « ok pour le dev », « c'est bon, lance », ou `/cadrage:valider`. Répondre à une question n'est pas
  valider : mets à jour les sections 9 et 10 et redemande.
- À la validation : `statut: validé`, section 10 complétée (datée) ; garde-fou actif → état `validé`.
- Code **étape par étape** : annonce l'étape, réalise-la, vérifie-la, coche-la dans la section 11.
- Écart au cadrage (fichier imprévu, règle découverte, impossibilité) : **arrête-toi**, expose-le,
  propose un amendement du cadrage, attends l'accord.
- Fin : `statut: réalisé` ; garde-fou actif → état `aucun`. Propose l'agent `verificateur-us`
  (`/us:verifier`), puis `/livrer`. Abandon : `statut: abandonné`, état `aucun`.

## 5. Plusieurs repos
Un cadrage `repos: [back, front]` est commun : dans une session, réalise **uniquement** les étapes du
repo courant (`[back]` ou `[front]`), puis dis quelles étapes restent dans l'autre repo. Dans la session
de l'autre repo, relis le cadrage (`/cadrage:statut`) au lieu d'en refaire un.

## Règles
- Aucun code avant validation explicite (complet) ou « ok » (léger).
- Logique métier côté back ; droits décidés côté back, le front masque seulement.
- Préfère les ajouts non invasifs ; fichiers non possédés → section 8, accord obligatoire.
- Vrai choix de conception : 2 ou 3 options, une recommandation.

## Pièges connus
- Prendre une réponse à une sous-question pour une validation.
- Oublier les cadrages antérieurs de la feature, ou les écarts déjà acceptés.
- Oublier les données existantes (migration, valeurs par défaut) et les écrans qui réutilisent le code.
- Réaliser dans un repo les étapes de l'autre.

## Ce qu'il faut rendre
- Complet : chemin du fichier de cadrage, résumé des sections 2, 9 et 11, puis la question de validation.
- Léger : les 10 lignes et « OK pour que je code ? ».
- Modèle d'US (pour rédiger une US) : `<racine_specs>/_modeles/user-story.md`.
