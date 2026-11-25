# Projet <NOM>

<!-- Budget : 60 lignes. Écris ce que le code ne dit pas. Standards : README du kit, section « Décrire un projet ». -->

## En bref
- <Ce que fait le produit, pour qui, en 2-3 lignes.>
- Modules principaux : <module A> (<rôle>), <module B> (<rôle>).
- Règles métier détaillées : `regles-metier.md` (importé).

## Repos
- `<repo-back>` : <stack en une ligne>.
- `<repo-front>` : <stack en une ligne>.
- <Comment ils communiquent ; livraison : une MR par repo, ⚠️ dépendance si une évolution touche les deux.>

## Branches
- Branche cible des MR : `<develop>`.
- Branches partagées (push direct interdit) : `<develop>`, `<main>`.

## Conventions communes
- Fins de ligne : <CRLF | LF>.
- Tests : <politique : quels repos ont des tests, lesquels n'en ont pas>.
- Outil de suivi / forge : <GitLab, Jira…>.
- <Autre convention qui surprendrait un nouveau.>

## Spécificités techniques du projet
<!-- Complète les standards du kit sans les modifier : ce qui est propre à ce projet. -->
- Chemins réels : <ex. src/<package>/<module>/{models,schemas,services,api,utils}, src/app/core/...>.
- Modules de permissions et services transverses : <noms exacts des fichiers et fonctions>.
- Codes d'erreur attendus par le front : <CODE> → <situation>.
- Politique de tests : <back : pytest sur … ; front : aucun / … >.
- Commandes : <test ciblé, lint, build, migrations>.

## Fichiers à ne pas modifier sans accord
- `<chemin/fichier>` : <raison : autre équipe, transverse, généré…>.

## Pièges fréquents
- <Erreur qu'un nouveau commettrait, une ligne, avec la bonne pratique.>

## Erreurs connues
- Catalogue de dépannage : `.gemini/projet/erreurs-connues.md` (lu lors d'un diagnostic).
