---
name: user-stories
description: >-
  [Skill] Lire, retrouver, référencer ou contrôler les User Stories (US) locales du projet : résolution de
  "US-12", "F03/US-12", "F03" ou d'un chemin, lecture de la feature et des maquettes, statuts, contrôle
  des écarts entre une demande ou du code et les règles RG / critères CA d'une US. À utiliser pour
  "US", "user story", "feature", "Fxx", "US-xx", "spécification", "spec", "maquette", "mockup",
  "écart", "conforme", "conformité", "règle de gestion", "critère d'acceptation". Pour préparer le
  développement d'une demande : skill cadrer-evolution (qui utilise ce skill).
---

# User Stories locales

## Où sont les US
- Racine (`<racine>`) : ligne « Racine des US » du bloc « Kit PAD » du `GEMINI.md` du repo. Elle doit être
  un **chemin absolu situé hors de tout repo Git** (le dossier `spec` est à côté des repos, jamais dedans).
  Absente, relative (`spec`, `./spec`) ou dans le repo (`git rev-parse --show-toplevel`) : n'écris rien,
  ne crée aucun dossier `spec` dans le repo, dis-le et demande le chemin. Ne cherche pas au hasard sur le disque.
- Arborescence : `F<NN>-<slug>/feature.md`, `F<NN>-<slug>/US-<NN>-<slug>.md`, `maquettes/`, `cadrages/`.
  Mode d'emploi : `<racine>/README.md` ; modèles : `<racine>/_modeles/`.
- Racine illisible (« path not in workspace ») : demande à l'utilisateur `/directory add <racine>`
  ou de relancer `gemini --include-directories <racine>`.

## Résoudre une référence
1. `F03/US-12` → `glob` `<racine>/F03-*/US-12-*.md`. `US-12` seule → `<racine>/F*/US-12-*.md`.
   `F03` → `<racine>/F03-*/` (feature.md + toutes ses US). `@chemin` → ce fichier.
2. Aucun fichier, ou plusieurs : dis-le, liste les candidats, demande. Ne choisis pas à la place.
3. Lis toujours la `feature.md` parente (règles transverses `RT-xx`, glossaire) en plus de l'US.
4. Lis les maquettes listées dans le champ `maquettes` de l'en-tête (`read_file` lit les images).
5. Sans référence explicite (en cadrage) : cherche les US probables (`grep_search` des mots-clés de la
   demande dans les titres et les règles) et **propose-les** ; l'utilisateur confirme.

## Statut et fraîcheur
- `validée` : fait foi. `brouillon` : contexte ; écart = avertissement, ne bloque pas.
  `obsolète` : ignorée, sauf demande explicite.
- Rappelle `copie_le` dans tout rapport d'écart ; copie de plus de 30 jours → suggère de revérifier
  la source (`source`, `version_source`).

## Maquettes
- Une maquette donne la **forme** (disposition, composants, libellés, ordre des champs), pas le fond
  (valeurs, couleurs exactes) : données et design system du projet priment.
- Texte de l'US et maquette se contredisent : le **texte prévaut**, signale l'écart.
- Ne recopie pas au pixel près : réutilise les composants partagés et les règles front du projet
  (accessibilité, variables de style).

## Contrôle des écarts
À exécuter **uniquement** quand il est appelé par `/cadrer`, `/us:analyser`, `/us:verifier`, ou sur
demande explicite (« challenge cette US », « vérifie les écarts »). Jamais de toi-même avant de coder.

**US citée dans une demande ordinaire** (« implémente F03/US-12 ») : lis-la (avec sa feature et ses
maquettes) et suis-la, sans tableau d'écarts. Si la demande la contredit franchement, dis-le en **une
ligne** avant de coder, puis code ce qui est demandé.
1. Liste les RG, RT et CA des US concernées (statut `validée`, puis `brouillon` en avertissement).
2. Exclus les écarts déjà acceptés : section « Écarts acceptés » de l'US et cadrages `validé` ou
   `réalisé` de la feature (`<feature>/cadrages/`).
3. Compare à la demande (ou au code, en vérification) et rends le tableau :

| Règle | Ce que dit l'US | Ce que demande le développeur | Écart | Options |
|---|---|---|---|---|
| F03/US-12 RG-02 | … | … | contradiction / ajout hors US / omission | a / b / c |

4. Options pour chaque écart :
   - **(a)** suivre l'US ;
   - **(b)** suivre la demande et consigner l'écart comme accepté (dans le cadrage, et dans
     « Écarts acceptés » de l'US **après accord**) ;
   - **(c)** clarifier avec le métier : rédige la question à poser au responsable produit.
5. Tant que l'utilisateur n'a pas tranché un écart sur une US `validée`, ne code pas la partie
   concernée. Aucun écart : dis-le en une ligne.

## Règles
- Ne modifie jamais une US, ni son `statut`, sans accord explicite. Montre d'abord le diff.
- N'invente aucune règle : ce que l'US ne dit pas est un point ouvert, pas une règle.
- Cite toujours la règle par sa référence complète (`F03/US-12 RG-02`).

## Pièges connus
- Prendre une US `brouillon` ou `obsolète` pour la référence.
- Oublier la `feature.md` : les règles transverses s'appliquent à toutes ses US.
- Signaler comme défaut un écart déjà accepté dans un cadrage.
- Reproduire une valeur vue sur une maquette comme si c'était une règle.

## Ce qu'il faut rendre
- US lues : référence, titre, statut, `copie_le` (et alerte si plus de 30 jours).
- Le tableau des écarts (ou « Aucun écart avec les US citées. »).
- Les points ouverts de l'US qui touchent la demande.
