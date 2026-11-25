# Modèle d'US consolidée

Utilise ce modèle pour rédiger une user story validée. Remplace les crochets. Laisse
« À confirmer » quand une information manque : n'invente rien.

---

## [Titre court de l'US]

**En tant que** [rôle défini dans le contexte du projet]
**je veux** [action]
**afin de** [bénéfice métier].

### Contexte
- Module : [module ou domaine du projet].
- Écran(s) concerné(s) : [liste].
- Existant : [ce qui se passe aujourd'hui, en 2-3 puces].

### Règles de gestion
- **RG-01** — [règle précise, testable].
- **RG-02** — [règle].
- **RG-03** — Droits : [qui peut faire quoi, selon le statut].
- **RG-04** — Erreurs : [cas d'erreur, code HTTP, `code` renvoyé, message affiché, emplacement].

### Critères d'acceptation

```gherkin
Fonctionnalité: [titre]

  Scénario: [cas nominal]
    Étant donné [contexte : rôle, statut, données]
    Quand [action de l'utilisateur]
    Alors [résultat observable]
    Et [résultat complémentaire]

  Scénario: [cas refusé par les droits]
    Étant donné un utilisateur [rôle] hors de son périmètre
    Quand il tente [action]
    Alors il reçoit un refus (403)
    Et l'entrée de menu correspondante n'est pas affichée

  Scénario: [cas d'erreur métier]
    Étant donné [donnée en conflit]
    Quand [action]
    Alors un message s'affiche sous le champ [champ]
```

### Impacts techniques
- Back : [fichiers, migration oui/non].
- Front : [fichiers].
- Dépendance de livraison : [⚠️ MR back et front à livrer ensemble ?].

### Points ouverts
1. [Question] — proposition par défaut : [réponse].
2. [Question] — proposition par défaut : [réponse].

### Hors périmètre
- [Ce que l'US ne couvre pas explicitement.]
