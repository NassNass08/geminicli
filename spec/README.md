# Dossier des spécifications (User Stories)

Ce dossier est la **référence fonctionnelle commune** à tous les repos du projet (back et front). Il est
placé hors des repos (copié une fois par projet, à côté d'eux) : il n'est jamais commité. Gemini y lit
les US, les maquettes et les cadrages. Son chemin se déclare dans le bloc « Kit PAD » du `GEMINI.md` de
chaque repo (ligne « Racine des US ») et dans `context.includeDirectories` de `settings.json`.

## Arborescence

```
spec/
├── README.md                ce fichier
├── _modeles/                feature.md, user-story.md, cadrage.md (à copier)
├── F01-<slug-feature>/
│   ├── feature.md           description de la feature + liste de ses US
│   ├── US-01-<slug>.md
│   ├── maquettes/US-01-<ecran>.png
│   └── cadrages/AAAA-MM-JJ-<sujet>.md
└── _hors-feature/cadrages/  cadrages qui ne relèvent d'aucune feature
```

## Conventions
- Identifiants : ceux de l'outil de spécification s'ils existent ; sinon `F<NN>` pour une feature,
  `US-<NN>` pour une story, numérotée dans sa feature. Référence complète : `F03/US-12`.
- Noms de dossiers et de fichiers en kebab-case, sans accents ni espaces.
- Maquettes en PNG ou JPG, nommées par l'US qu'elles illustrent (`US-12-detail.png`).
- Règles de gestion `RG-01`, `RG-02`… (une règle = une phrase testable) ; critères d'acceptation
  `CA-01`… en Gherkin (`Étant donné / Quand / Alors`).

## Statuts d'une US (champ `statut` de l'en-tête)
- `validée` : fait foi ; tout écart avec une demande est signalé avant de coder.
- `brouillon` : lue comme contexte ; un écart donne un simple avertissement.
- `obsolète` : ignorée (sauf demande explicite). La feature `F00-exemple` est obsolète exprès.

Seul toi changes un statut. Gemini ne modifie jamais une US sans ton accord explicite.

## Saisir une US depuis l'outil de spécification
1. Copie le texte de l'US (titre, description, règles, critères).
2. Dans Gemini : `/us:nouvelle F03 <texte collé>`. Gemini numérote les RG et CA, liste ce qui manque
   ou est ambigu (sans rien inventer), propose le chemin, puis écrit le fichier après ton accord, en
   `statut: brouillon`.
3. Relis, ajoute les maquettes dans `maquettes/`, renseigne `source`, `version_source` et `copie_le`,
   puis passe le statut à `validée`.
4. À la main : copie `_modeles/user-story.md` et remplis-le.

La copie peut dériver de la source : `copie_le` est rappelé dans chaque rapport d'écart, et une copie
de plus de 30 jours déclenche une suggestion de revérifier la source.

## Référencer une US dans un prompt
- `US-12`, `F03/US-12`, `F03` (toute la feature), ou plusieurs références : « implémente F03/US-12 ».
- Ou le chemin : `@<racine>/F03-.../US-12-....md`.
Gemini lit aussi la `feature.md` parente et les maquettes listées dans l'en-tête de l'US.

## Maquettes
Une maquette donne **la forme** (disposition, composants, libellés, ordre des champs), pas le fond
(valeurs, couleurs exactes) : les données et le design system du projet priment. Si le texte de l'US et
la maquette se contredisent, **le texte prévaut** et l'écart est signalé.

## Cadrages
Un cadrage est un **plan approuvé** : `/cadrer` le prépare en Plan Mode (lecture seule), tu l'approuves
dans la fenêtre d'approbation de Gemini CLI, puis Gemini l'enregistre dans `<feature>/cadrages/`
(modèle `_modeles/cadrage.md` : partie fonctionnelle, partie technique, suivi). Statuts : `validé`
(approuvé), `réalisé`, `abandonné`. Ce sont les décisions durables du projet : Gemini les relit avant tout
nouveau cadrage de la même feature. Reprendre un cadrage : `/us:lister`, puis `/cadrer <chemin>`.

## Commandes utiles
`/us:lister [Fxx]`, `/us:nouvelle`, `/us:analyser <US>`, `/us:verifier <références>`, `/cadrer <demande>`.
`/us:lister` montre aussi les cadrages approuvés qui ont des étapes restantes.
Le cadrage et le contrôle des écarts ne se font que sur commande (ou demande explicite).
