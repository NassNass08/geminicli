---
id: US-01
titre: Créer un élément
feature: F00
statut: obsolète
perimetre: [back, front]
source: aucune (exemple du kit)
version_source: 1
copie_le: 2026-01-01
maquettes: []
---

# US-01 — Créer un élément

**En tant que** utilisateur **je veux** créer un élément **afin de** le retrouver dans la liste.

## Règles de gestion
- **RG-01** — Le nom de l'élément est obligatoire et fait au plus 100 caractères.
- **RG-02** — Deux éléments ne peuvent pas avoir le même nom (comparaison sans tenir compte de la casse).

## Critères d'acceptation
```gherkin
# CA-01 — Nom en double
Étant donné un élément nommé « Alpha »
Quand je crée un élément nommé « alpha »
Alors un message indique que le nom existe déjà
```
