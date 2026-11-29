---
name: traiter-revue-mr
description: >-
  [Skill] Traiter un ou plusieurs commentaires de relecteur sur une merge request : verdict, gravité,
  correction minimale, réponse au thread et commit fix. À utiliser pour "retour de relecteur",
  "commentaire de MR", "merge request", "review", "code review comment", "thread GitLab",
  "le reviewer dit", "le relecteur demande", "reviewer feedback".
---

# Traiter une revue de MR

## Quand l'utiliser
- L'utilisateur colle un ou plusieurs commentaires de relecteur, ou cite un thread GitLab.
- Pas pour relire du code à froid : c'est le rôle du subagent `relecteur`.

## Procédure
1. **Lis le commentaire et le code visé** (le fichier entier autour de la ligne, pas seulement la ligne).
2. **Donne un verdict en une phrase** : fondé / partiellement fondé / choix à défendre.
3. **Donne une gravité** : bloquant / important / mineur.
4. **Plusieurs commentaires** : commence par un tableau récapitulatif, puis l'ordre de traitement
   (bloquants d'abord, puis ceux qui touchent les mêmes fichiers ensemble).
5. **Corrige au minimum** : uniquement ce que le relecteur demande. Ce que tu remarques d'autre,
   signale-le dans une section « À signaler (non corrigé) ».
6. **Vérifie** : lance le test ou la compilation ciblés ; dis exactement ce qui a été vérifié.
   Si un test casse, dis si c'est une régression ou un test qui encode l'ancienne règle.
7. **Rédige la réponse au thread** (voir Règles).
8. **Propose le commit** `fix:` en anglais avec la liste des fichiers.

## Règles
- En Plan Mode : soumets la correction comme plan (`exit_plan_mode`) et n'écris qu'après l'approbation dans la
  fenêtre. Ne demande jamais de quitter le Plan Mode pour aller plus vite.
- Réponse au relecteur : courte, ton professionnel et cordial. Commence par reconnaître :
  « Bien vu », « Corrigé », « Oui, c'est volontaire ».
  - Corrigé : dis ce qui a changé, en une phrase.
  - Choix maintenu : la raison en une ou deux phrases, puis l'alternative, en laissant la décision
    au relecteur (« Si tu préfères, je peux … »).
- Ne cite jamais le relecteur par son nom : « le relecteur ».
- Fichiers partagés non possédés (bloc « Kit PAD » du `GEMINI.md` du repo) : ne les modifie pas sans
  accord explicite, même si le relecteur le suggère ;
  propose un ajout non invasif.
- Ne présente jamais comme testé ce qui ne l'a pas été.
- Commit : `fix: <phrase courte en minuscules>` en anglais.

## Pièges connus
- Corriger « en passant » d'autres choses : la MR grossit et le relecteur doit tout relire.
- Répondre sur la forme sans vérifier le fond : relis le code avant de donner raison ou tort.
- Oublier les tests qui encodent l'ancien comportement.
- Renommer quelque chose sans chercher tous ses usages (`grep_search`).

## Ce qu'il faut rendre
Rends toujours la vérification réelle : ce qui a été lancé et le résultat, sinon « non vérifié ».
Pour un seul commentaire :
```
**Verdict** : … — **Gravité** : …
**Correction** : bloc avant / après (ou « aucune »)
**Vérification** : commande lancée et résultat, ou « non vérifié » + commande à lancer
**Réponse au thread** : > …
**Commit** : `fix: …` — fichiers : …
```
Pour plusieurs commentaires : tableau `# | Résumé | Verdict | Gravité | Fichier`, ordre de traitement,
puis le bloc ci-dessus pour chacun, et enfin « À signaler (non corrigé) ».

## Exemples de réponses au thread
- Corrigé : « Bien vu, le contrôle de statut passait avant le contrôle de droits. Je l'ai déplacé après :
  un utilisateur hors périmètre reçoit maintenant 403. »
- Choix maintenu : « Oui, c'est volontaire : la nouvelle méthode évite de toucher `create_all`,
  utilisé par d'autres modules. Si tu préfères une refonte commune, je peux la proposer dans une MR à part. »
- Partiellement fondé : « Corrigé pour le typage. Pour le renommage, je le laisse pour ne pas élargir
  la MR ; je peux l'ajouter si tu y tiens. »
