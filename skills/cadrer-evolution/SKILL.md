---
name: cadrer-evolution
description: >-
  [Skill] Cadrer une demande avant tout développement : comprendre le besoin métier et le code, puis
  proposer un plan fonctionnel et technique en Plan Mode, sans écrire de code tant que le développeur
  ne l'a pas approuvé. Pour "/cadrer", "cadre cette demande", "cadrage", "challenge cette demande",
  "prépare le développement de", "frame this request".
---

# Cadrer une demande

**Règle d'or : aucun fichier modifié, aucune commande qui modifie quoi que ce soit, tant que le plan
n'est pas approuvé dans la fenêtre d'approbation du Plan Mode. Aucun code, même « évident », même
partiel. Un « ok », un « go » ou une réponse à une question dans la conversation n'est pas une
approbation : rappelle d'approuver dans la fenêtre.**

## Étape 0 — Plan Mode
- Pas en Plan Mode : appelle `enter_plan_mode` **avant toute autre action**.
- Outil indisponible ou Plan Mode bloqué (mode YOLO, désactivé par l'entreprise) : dis en une ligne que
  la garantie « rien sans approbation » ne tient plus techniquement. Présente ensuite le plan dans la
  conversation et n'écris rien tant que l'utilisateur n'a pas répondu exactement « plan approuvé ».
- Ne contourne jamais la lecture seule : pas d'écriture par le shell, pas de demande de quitter le Plan Mode.

## Étape 1 — La demande
- Rien n'a été décrit : demande la description de l'évolution et **attends**. Le message suivant fait
  partie du cadrage ; ce n'est pas un ordre de coder.
- Reformule la demande en une phrase. Floue : pose la question avant d'explorer.
- Chemin d'un cadrage existant (`.../cadrages/<fichier>.md`) : relis-le au lieu d'en créer un, et
  soumets ses étapes restantes pour le repo courant (section « Plusieurs repos »).

## Étape 2 — Comprendre (lecture seule)
Racine des US (`<racine>`) : ligne « Racine des US » du bloc « Kit PAD » du `GEMINI.md` du repo. Règle de
la racine du skill `user-stories` : chemin absolu hors du repo, sinon demande-le. Sources :
- les US citées ou probables (skill `user-stories`), leur `feature.md` et leurs maquettes ;
- les cadrages `validé` ou `réalisé` de la feature (`<feature>/cadrages/`) : décisions déjà prises ;
  ne les contredis pas sans le signaler ;
- les règles métier du `GEMINI.md` du repo ;
- le code : `codebase_investigator` pour cartographier, puis lis les fichiers concernés et cite
  `fichier:ligne`.
Shell : seulement les commandes git en lecture seule (`git status`, `git diff`, `git log`,
`git show`, `git rev-parse`), qui demandent confirmation. Refusée : donne la commande à lancer et
travaille sur ce que l'utilisateur colle.

## Étape 3 — Challenger
- Contrôle des écarts avec les US : procédure du skill `user-stories` (tableau, options a / b / c).
- Repère les cas limites, les données existantes (migration, valeurs par défaut), les écrans et routes
  qui réutilisent le code, les droits.
- Pose les **questions bloquantes** avec `ask_user`, en un seul lot, avant de rédiger le plan.

## Étape 4 — Rédiger le plan
Dans le dossier des plans de Gemini CLI, en suivant `<racine>/_modeles/cadrage.md` :
- **Partie A — Fonctionnel** : demande, besoin métier compris, US et écarts, règles et cas limites,
  questions ouvertes.
- **Partie B — Technique** : existant, impacts back et front, fichiers non possédés, risques, plan par
  étapes, tests. Place chaque nouveau fichier selon la section 1 du standard concerné (`standards-back`,
  `standards-front` sections 1 et 6). Étapes back dans l'ordre du « Mode d'emploi » de `standards-back`
  (modèle → migration → schéma → service → permissions → route → tests), puis étapes front.
- Chaque étape : préfixe `[back]` ou `[front]`, et une vérification (commande du bloc « Kit PAD »).
- Toute supposition s'écrit « Hypothèse à vérifier ».

## Étape 5 — Présenter et itérer
- Dans la conversation, résume : le besoin compris ; les écarts et les questions restantes ; les étapes,
  en une ligne chacune.
- Soumets le plan avec `exit_plan_mode`. Commenté ou rejeté : révise et resoumets, autant de fois que
  nécessaire.

## Après approbation
Gemini CLI est sorti du Plan Mode : le développeur a approuvé dans la fenêtre.
1. Enregistre le plan dans `<racine>/<feature>/cadrages/<AAAA-MM-JJ>-<sujet>.md` (ou
   `<racine>/_hors-feature/cadrages/`), avec `statut: validé`, `approuve_le` et la section 13
   « Décisions prises » complétée et datée. Montre le chemin. C'est la première écriture.
2. Réalise **uniquement** les étapes du repo courant (`[back]` ou `[front]`), une par une : annonce
   l'étape, réalise-la, vérifie-la, coche-la dans la section 11.
3. Au moindre écart (fichier imprévu, règle découverte, impossibilité) : arrête-toi, appelle
   `enter_plan_mode` et soumets l'amendement du cadrage.
4. Fin : `statut: réalisé`, puis propose `/us:verifier` et `/livrer`. Abandon : `statut: abandonné`.

## Plusieurs repos
Un cadrage `repos: [back, front]` est commun : dans une session, réalise **uniquement** les étapes du
repo courant, puis dis quelles étapes restent dans l'autre. Dans l'autre repo, `/us:lister` retrouve le
cadrage ; `/cadrer <chemin du cadrage>` le relit en Plan Mode et soumet les étapes restantes de ce repo
pour approbation.

## Règles
- Logique métier côté back ; droits décidés côté back, le front masque seulement.
- Préfère les ajouts non invasifs ; fichiers non possédés → section 9 du plan, accord obligatoire.
- Vrai choix de conception : 2 ou 3 options, une recommandation.

## Pièges connus
- Prendre un « ok », un « go » ou une réponse à une question pour une approbation.
- Coder une partie « évidente » avant l'approbation.
- Prendre la description envoyée après le lancement du cadrage pour un ordre de coder.
- Oublier les cadrages antérieurs ou les écarts déjà acceptés.
- Oublier les données existantes (migration, valeurs par défaut) et les écrans qui réutilisent le code.
- Réaliser dans un repo les étapes de l'autre.
