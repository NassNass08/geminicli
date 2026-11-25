# Règles métier <NOM>

En cas de contradiction avec le code, le code fait foi : signale l'écart à l'utilisateur.

<!-- Budget : 150 lignes. Valeurs exactes (codes, statuts, libellés). Standards : README du kit, section « Décrire un projet ». -->

## Généralités
- <Concept central> : <définition, relations (un X contient des Y), unités et formats>.

## <Module A>
- <Règle de gestion précise et testable.>
- Statuts : `<id>` = <libellé>, `<id>` = <libellé>. Transitions autorisées : <…>.
- Droits :

| Action | <Rôle 1> | <Rôle 2> |
|---|---|---|
| <Lire> | <Oui / Son périmètre> | <…> |

- Erreurs : <cas> → <code HTTP> avec `{"code": "<CODE>", "message": "..."}`, affiché <où>.

## Glossaire
- **<Terme>** : <définition en une ligne>.
