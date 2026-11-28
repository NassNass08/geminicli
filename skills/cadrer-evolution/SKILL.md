---
name: cadrer-evolution
description: >-
  Cadrer et challenger une demande AVANT d'écrire du code, uniquement quand l'utilisateur le demande :
  confronter la demande aux US et au code, persister le cadrage dans un fichier, obtenir la validation,
  puis coder étape par étape. À utiliser pour "/cadrer", "cadre cette demande", "cadrer", "cadrage",
  "challenge cette demande", "challenger", "prépare le développement de", "frame this request".
---

# Cadrer une demande

## Quand l'utiliser
- Sur `/cadrer`, ou quand l'utilisateur demande explicitement de cadrer ou de challenger une demande.
- Jamais de toi-même : une demande de fonctionnalité sans `/cadrer` se code directement, sans questions
  de cadrage et sans suggérer `/cadrer`.

## Racine des US
Ligne « Racine des US » du bloc « Kit PAD » du `GEMINI.md` du repo (appelée `<racine>` ci-dessous).
Absente : dis-le et demande le chemin.

## 1. Préparer le cadrage
1. **Sources**, dans cet ordre :
   - US : références citées, sinon propose les US probables (skill `user-stories`) ;
   - cadrages existants de la feature (`<feature>/cadrages/`, statut `validé` ou `réalisé`) : ce
     sont des décisions prises ; ne les contredis pas sans le signaler ;
   - règles métier du `GEMINI.md` du repo ;
   - code : lis-le avant de proposer ; `git log --oneline origin/<branche cible>..HEAD` (branche cible
     du bloc « Kit PAD ») ;
   - la session en cours.
2. **Contrôle des écarts** avec les US : procédure du skill `user-stories` (tableau, options a / b / c).
3. **Crée le fichier** à partir de `<racine>/_modeles/cadrage.md` :
   `<racine>/<feature>/cadrages/<AAAA-MM-JJ>-<sujet>.md` (ou `<racine>/_hors-feature/cadrages/`),
   `statut: en_cours`. Montre le chemin avant d'écrire.
4. **Remplis les 13 sections** : demande, US et écarts, règles, existant, impacts back, impacts front,
   effets de bord, fichiers non possédés, questions (bloquantes / non bloquantes), décisions, plan par
   étapes (`[back]` puis `[front]`, chaque étape vérifiable), tests, hors périmètre. Supposition →
   « Hypothèse à vérifier ».
   Impacts et plan : place chaque nouveau fichier selon la section 1 du standard concerné
   (`standards-back`, `standards-front`, sections 1 et 6) ; étapes back dans l'ordre du « Mode d'emploi »
   de `standards-back` (modèle → migration → schéma → service → permissions → route → tests).
5. Pose les questions bloquantes, puis termine par : « Je valide ce cadrage et je passe au code ? »

## 2. Validation et développement
- Seule une validation **du cadrage dans son ensemble** déclenche le code : « validé », « go »,
  « ok pour le dev », « c'est bon, lance », ou `/cadrage:valider`. Répondre à une question n'est pas
  valider : mets à jour les sections 9 et 10 et redemande.
- À la validation : `statut: validé`, section 10 complétée (datée).
- Code **étape par étape** : annonce l'étape, réalise-la, vérifie-la, coche-la dans la section 11.
- Écart au cadrage (fichier imprévu, règle découverte, impossibilité) : **arrête-toi**, expose-le,
  propose un amendement du cadrage, attends l'accord.
- Fin : `statut: réalisé`. Propose l'agent `verificateur-us` (`/us:verifier`), puis `/livrer`.
  Abandon : `statut: abandonné`.

## 3. Plusieurs repos
Un cadrage `repos: [back, front]` est commun : dans une session, réalise **uniquement** les étapes du
repo courant (`[back]` ou `[front]`), puis dis quelles étapes restent dans l'autre repo. Dans la session
de l'autre repo, retrouve le cadrage avec `/us:lister` et relis-le au lieu d'en refaire un.

## Règles
- Aucun code avant la validation explicite du cadrage.
- Logique métier côté back ; droits décidés côté back, le front masque seulement.
- Préfère les ajouts non invasifs ; fichiers non possédés → section 8, accord obligatoire.
- Vrai choix de conception : 2 ou 3 options, une recommandation.

## Pièges connus
- Prendre une réponse à une sous-question pour une validation.
- Oublier les cadrages antérieurs de la feature, ou les écarts déjà acceptés.
- Oublier les données existantes (migration, valeurs par défaut) et les écrans qui réutilisent le code.
- Réaliser dans un repo les étapes de l'autre.

## Ce qu'il faut rendre
- Le chemin du fichier de cadrage, le résumé des sections 2, 9 et 11, puis la question de validation.
- Modèle d'US (pour rédiger une US) : `<racine>/_modeles/user-story.md`.
