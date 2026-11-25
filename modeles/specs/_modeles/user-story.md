---
id: US-<NN>
titre: <Titre court>
feature: F<NN>
statut: brouillon        # brouillon | validée | obsolète (toi seul le changes)
perimetre: [back, front] # repos concernés
source: <lien vers l'US dans l'outil de spécification>
version_source: <numéro ou date de version de la source>
copie_le: <AAAA-MM-JJ>
maquettes: []            # ex. [maquettes/US-<NN>-<ecran>.png]
---

# US-<NN> — <Titre court>

**En tant que** <rôle>
**je veux** <action>
**afin de** <bénéfice>.

## Contexte
- <Écran, situation, existant en 2-3 puces.>

## Règles de gestion
<!-- Une règle = une phrase testable, avec les valeurs exactes (seuils, opérateurs, statuts, codes). -->
- **RG-01** — <règle>.

## Critères d'acceptation
```gherkin
# CA-01 — <titre du critère>
Étant donné <contexte>
Quand <action>
Alors <résultat observable>
```

## Maquettes
<!-- Pour chaque maquette : ce qu'elle impose (disposition, libellés, éléments) et ce qui est indicatif. -->
- `maquettes/<fichier>` — impose : <…> ; indicatif : <…>.

## Hors périmètre
- <Ce que l'US ne couvre pas.>

## Points ouverts
1. <Question à poser au métier.>

## Écarts acceptés
<!-- Ajoutés seulement avec ton accord, avec le lien du cadrage qui les a validés. -->
- <RG/CA concerné> — <écart> — cadrage : `cadrages/<fichier>.md`.
