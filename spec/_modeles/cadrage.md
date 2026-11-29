---
id: CAD-<AAAA-MM-JJ>-<sujet>
statut: validé            # validé (plan approuvé) | réalisé | abandonné
us: []                    # ex. [F03/US-12]
repos: [back, front]      # repos concernés par le plan
date: <AAAA-MM-JJ>
approuve_le: <AAAA-MM-JJ>
---

# Cadrage — <sujet>

# Partie A — Fonctionnel

## 1. Demande
<La demande reformulée en une phrase.>

## 2. Besoin métier compris
<Qui, quoi, pourquoi, en langage métier.>

## 3. US de référence et écarts
US lues : <références, statut, copie_le>.

| Règle (RG/CA) | Ce que dit l'US | Ce que demande le développeur | Écart | Décision |
|---|---|---|---|---|

## 4. Règles métier et cas limites
- <RG de l'US ou du GEMINI.md du repo qui s'appliquent ; cas limites (vide, zéro, doublon, droits).>

## 5. Questions ouvertes
- Bloquantes : <…>
- Non bloquantes : <…>

# Partie B — Technique

## 6. Existant
<Comment le code fonctionne aujourd'hui (fichier:ligne) ; cadrages antérieurs pris en compte.>

## 7. Impacts back
<Fichiers, endpoints, droits, erreurs, migrations.>

## 8. Impacts front
<Fichiers, stores, composants, UX, maquettes.>

## 9. Fichiers non possédés touchés (à faire valider)

## 10. Effets de bord et risques

## 11. Plan par étapes
<!-- Back puis front ; chaque étape vérifiable ; préfixe [back] ou [front] ; cocher au fil du dev. -->
- [ ] 1. [back] <étape> — vérification : <commande>.

## 12. Tests et vérifications

# Partie C — Suivi

## 13. Décisions prises
<Décisions issues des questions et des écarts ; datées.>

## 14. Hors périmètre
