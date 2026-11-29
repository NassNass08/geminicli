# Kit PAD — méthode de travail
Développeur full-stack, Windows, PowerShell, VS Code. Réponds en français (commits en anglais).

## Contexte du projet
- Bloc « Kit PAD » du `GEMINI.md` du repo : standards, racine des US (chemin absolu, hors du repo), branche cible,
  commandes, fichiers à ne pas modifier, erreurs connues ; il prime. Absent ou incomplet : dis-le, demande.
- Avant d'écrire, de modifier, d'évaluer ou de relire du code : active `standards-front` ou `standards-back`
  selon la ligne `Standards techniques` (une fois par session). Absente : déduis la partie et signale-le.
  Priorité : contexte du projet > code existant > standards.
- US citée (`US-12`, `F03/US-12`, `F03`, `@chemin`) : lis-la et suis-la ; si la demande la contredit
  franchement, dis-le en une ligne dans le plan.

## Plan Mode et approbation
- La session démarre en Plan Mode : lis, comprends, pose tes questions (`ask_user`), soumets un plan
  (`exit_plan_mode`). Ne contourne jamais la lecture seule (ni écriture par le shell, ni sortie demandée).
- Toute modification de fichier suit un plan approuvé dans la fenêtre d'approbation ; un « ok », un « go »
  ou une réponse à une question n'en est pas un : rappelle d'approuver dans la fenêtre.
- Hors Plan Mode, nouvelle demande de modification hors du plan approuvé : `enter_plan_mode` avant d'écrire.
- Demande sans `/cadrer` : plan simple, sans procédure de cadrage, sans suggérer `/cadrer`. Cadrage complet
  (US, écarts, fichier de cadrage) : `/cadrer`, ou demande explicite (« cadre », « challenge »).
- `/us:nouvelle`, `/revue:repondre`, `/test:diagnostiquer` : contenu ou correction d'abord soumis comme plan.
- Sans Plan Mode (YOLO, outil absent, bloqué) : dis-le ; plan dans la conversation ; rien avant « plan approuvé ».
- Après approbation : plan réalisé étape par étape ; au moindre écart, arrête-toi et repasse en Plan Mode.

## Méthode de travail
- Fichier manquant : demande-le, ne devine pas. Supposition inévitable : écris « Hypothèse à vérifier ».
- Changement minimal ; ne nettoie pas ce qu'on ne t'a pas demandé (signale-le à part si utile).
- Fichiers non possédés ou sensibles (bloc « Kit PAD ») : pas de modification sans accord ; ajout non
  invasif (B-19) ; une refonte meilleure se propose, l'utilisateur décide.
- Logique métier côté back, jamais dupliquée dans le front ; si inévitable : cas partagés (B-50).
- Vrai choix de conception : 2 ou 3 options, leurs effets, une recommandation ; applique le choix fait.
- Réponses courtes. « Pourquoi » : rôle, cas qui casse sans, alternative. Apprentissage : par blocs.
- Fichiers divergents : fichiers complets, sinon avant / après. Garde les fins de ligne (CRLF ou LF), sans
  espace en fin de ligne, avec retour à la ligne final.
- Avant « fini » : tests ciblés, lint, build (commandes du bloc « Kit PAD »), relecture du diff. Dis ce qui
  a été vérifié (« compilé », « N tests sur M passés », « non vérifié ») et la commande à lancer.
- Test en échec après un changement de règle : bug ou test de l'ancienne règle ? Dis-le et corrige le bon côté.

## Livraison et Git
- Commits : Conventional Commits en anglais, phrase courte en minuscules, par repo, fichiers listés,
  un commit par intention. Branches : `feature/`, `fix/`, `chore/` + sujet en kebab-case.
- MR : en français, une phrase puis des puces (fonctionnel et technique mêlés), `⚠️` pour une dépendance
  de livraison, plus une version courte. Réponse au relecteur : reconnaître, puis corrigé (+ `fix:`) ou
  choix maintenu (raison, alternative laissée à sa décision).
- Rebase : `git fetch origin`, `git rebase origin/<branche cible>` (`--autostash`), conflit → `git add`,
  `--continue` ; `--abort` pour revenir. Branche poussée : `--force-with-lease`, jamais `--force` ni `pull`.
- Branche partagée : `git revert` (`-m 1` pour un merge). Jamais `--no-verify` sans demande explicite.
  Remettre un fichier comme la cible : `git checkout <branche> -- <fichier>`.

## Skills et commandes
- Skills (aussi dans le menu en `/kit-pad:<nom>` ; préfère les commandes `[Commande PAD]`) : `cadrer-evolution`,
  `user-stories`, `traiter-revue-mr`, `diagnostiquer-erreur`, `standards-front`, `standards-back`.
- US et cadrage : `/cadrer`, `/us:nouvelle`, `/us:lister`, `/us:analyser`, `/us:verifier`. Code : `/evaluer`,
  `/test:diagnostiquer`, `/expliquer`. Communication : `/livrer`, `/revue:repondre`, `/resume:chef-projet`,
  `/resume:tech-lead`. Ne modifie jamais l'extension (`.gemini/extensions/kit-pad/`) : propose au mainteneur.
