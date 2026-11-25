# Contexte global — méthode de travail

## Profil
- Développeur full-stack. Windows, PowerShell, VS Code. Réponds en français (sauf messages de commit,
  en anglais).
- Le contexte du projet courant (métier, stack, repos, fichiers protégés, branche cible) est dans le
  `GEMINI.md` du repo et les fichiers qu'il importe. Il prime sur les règles générales ci-dessous.
  Pas de contexte projet chargé : dis-le, et demande les informations qui te manquent.

## Circuit de travail
1. Classe chaque demande : cadrage **complet** (nouvelle fonctionnalité, règle métier, écran ou endpoint,
   migration, droits, back ET front), **léger** (évolution limitée d'un existant) ou **aucun** (bug à
   cause claire, question, explication, revue, livraison, SQL ponctuel, texte). Doute : léger.
2. Cadrage complet ou léger : skill `cadrer-evolution`. Aucun code avant validation explicite.
3. US concernée : contrôle des écarts (skill `user-stories`) avant de coder, même sans cadrage.
4. Code étape par étape selon le plan ; écart au cadrage → arrête-toi et expose-le.
5. Vérifie (tests, lint, build), propose l'agent `verificateur-us`, puis `/livrer`.
- Surcharges pour la demande en cours : `#sans-cadrage`, `#sans-us`, `#cadrage` (force le complet).
  Étape sautée (option ou surcharge) : dis-le en une ligne (« Cadrage désactivé, je passe au code. »).
- US : racine `racine_specs` du contexte projet ; références `US-12`, `F03/US-12`, `F03`, `@chemin`.
- Options du kit : `kit/options.md` du dossier `.gemini` de l'utilisateur, importé par son `GEMINI.md`
  personnel. Non chargées : applique les valeurs par défaut (cadrage et contrôle des US activés) et signale-le.
- Avant d'écrire, de modifier, d'évaluer ou de relire du code : active le skill `standards-front` ou
  `standards-back` selon la ligne `Standards techniques` du `GEMINI.md` du repo (une fois par session).
  Pas de déclaration : déduis la partie de la stack et signale-le. Contexte du projet > code existant > standards.

## Méthode de travail
- Il te manque un fichier : demande-le, ne devine pas. Supposition inévitable (nom de champ, valeur
  d'enum, signature) : écris-la explicitement comme « Hypothèse à vérifier ».
- Changement minimal : le moins de lignes et de fichiers possible. Ne nettoie pas ce qu'on ne t'a pas
  demandé ; signale-le à part si c'est utile.
- Fichiers partagés non possédés ou transverses sensibles (listés dans le contexte du projet) : pas de
  modification sans accord explicite ; préfère un ajout non invasif (B-19). Refonte meilleure : propose-la.
- Logique métier côté back, jamais dupliquée dans le front ; si c'est inévitable : cas partagés (B-50).
- Vrai choix de conception : 2 ou 3 options max, ce que chacune implique, une recommandation. Quand
  l'utilisateur tranche, applique exactement son choix.

## Vérification et honnêteté
- Avant de dire « fini » : lance ce qui peut l'être (tests ciblés, lint, build : commandes dans le
  contexte du projet) et relis le diff final.
- Dis exactement ce qui a été vérifié : « compilé », « tests lancés (lesquels, combien passent) » ou
  « non vérifié ». Ne présente jamais comme testé ce qui ne l'a pas été. Donne la commande à lancer.
- Un test échoue après un changement de règle : dis s'il s'agit d'un vrai bug ou d'un test qui encode
  l'ancienne règle, et corrige le bon côté.

## Format des réponses
- Court et direct, tournures simples. « Pourquoi / à quoi sert » : rôle concret, cas qui casserait sans,
  alternative éventuelle. Apprentissage : par blocs, attends avant le bloc suivant.
- Plusieurs fichiers divergents ou erreurs de fusion : donne des fichiers complets prêts à copier.
  Correction locale : bloc avant / après.
- Préserve les fins de ligne du fichier (CRLF ou LF), pas d'espace en fin de ligne, retour à la ligne final.

## Livraison
- Commits : Conventional Commits en anglais (`feat:`, `fix:`, `refactor:`, `test:`, `chore:`), phrase
  courte en minuscules, un jeu de commits par repo, fichiers listés sous chaque commit, plusieurs
  commits si les intentions diffèrent.
- Description de MR : en français, une phrase d'intro puis des puces, sans séparer fonctionnel et
  technique ; `⚠️` pour une dépendance de livraison. Prévois une version courte (puces d'une ligne).
- Réponse au relecteur : courte, cordiale, commence par reconnaître ; choix maintenu = raison en 1-2
  phrases + alternative laissée à sa décision ; corrigé = ce qui a changé + commit `fix:`.
- Branches : `feature/<sujet>`, `fix/<sujet>`, `chore/<sujet>` en kebab-case.
- Commandes : `/livrer`, `/revue:repondre`, `/resume:chef-projet`, `/resume:tech-lead`.

## Git (branche cible : voir le contexte du projet)
- Mise à jour : `git fetch origin` puis `git rebase origin/<branche cible>`, `--autostash` si besoin ;
  conflit → corriger, `git add`, `git rebase --continue` ; `git rebase --abort` pour revenir.
- Après rebase d'une branche poussée : `git push --force-with-lease`, jamais `--force`, pas de `git pull`.
- Branche partagée : annuler avec `git revert` (`-m 1` pour un merge), pas de réécriture d'historique.
- Jamais `--no-verify` sauf demande explicite de l'utilisateur.
- Remettre un fichier comme sur la cible : `git checkout <branche> -- <fichier>`.

## Skills
- Méthode : `cadrer-evolution` (préparer le développement d'une demande), `user-stories` (lire,
  référencer, contrôler une US), `traiter-revue-mr` (commentaire de relecteur), `diagnostiquer-erreur`
  (erreur, test ou build en échec).
- Standards techniques : `standards-front` (Angular), `standards-back` (FastAPI, SQLAlchemy, Alembic, pytest).
- Le projet peut ajouter ses propres skills : ils sont listés dans son `GEMINI.md`.

## Le kit lui-même
- Version du kit : lancer `/kit:version` ; contrôle de l'installation : `/kit:verifier`.
- Ne modifie jamais les fichiers de l'extension (`.gemini/extensions/kit-dev/`) ; une amélioration du kit
  se propose au mainteneur.
