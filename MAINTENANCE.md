# Maintenance du Kit PAD

Pour le mainteneur du kit. L'utilisateur, lui, lit le [README](README.md).

## 1. Principes
- **Trois zones, jamais mélangées.**

  | Zone | Où | Qui la modifie |
  |---|---|---|
  | Code du kit | `%USERPROFILE%\.gemini\extensions\kit-pad\` (le clone de ce dépôt) | le mainteneur, par une version ; `git pull` sur les postes |
  | Données locales | `%USERPROFILE%\.gemini\pad\`, `GEMINI.md`, `settings.json` | l'utilisateur ; jamais une mise à jour |
  | Projet | chaque repo (`GEMINI.md`, `.gemini\…`) et le dossier des US | l'utilisateur ou l'équipe du projet |

  Le kit ne livre des deux dernières zones que des **modèles** (`modeles/`).
- **Ne jamais exiger de modification des données locales ou du projet hors version majeure.** Une
  nouvelle option doit avoir une valeur par défaut (dans `hooks/_commun.py` et dans le `GEMINI.md`
  de l'extension) pour fonctionner sans que l'utilisateur touche à son `options.md`.
- **Aucune règle dupliquée** : les standards (`skills/standards-*`) sont la référence technique ;
  ailleurs, une formulation courte qui renvoie à l'identifiant (`B-29`).
- **Contextes courts** : ils sont envoyés à chaque message.
- **Aucun modèle chargeable** : dans `modeles/`, pas de fichier nommé `GEMINI.md`, `SKILL.md` ou
  `*.toml` (suffixe `.modele`), car Gemini peut charger à la demande un `GEMINI.md` rencontré.

## 2. Faire une évolution
1. Branche depuis `main` (`feature/<sujet>`, `fix/<sujet>`).
2. Modification, puis la liste de vérification (section 4).
3. Entrée dans `CHANGELOG.md` (rubrique « À faire » comprise).
4. Merge request, relecture, merge.

## 3. Publier une version
1. Augmenter `version` dans `gemini-extension.json` (règle MAJEUR / MINEUR / CORRECTIF du CHANGELOG).
2. Ajouter l'entrée du CHANGELOG, datée.
3. Dérouler la liste de vérification (section 4) et le test sur un poste (section 5).
4. Créer le tag `vX.Y.Z` sur `main` (exactement `v` + la version du manifeste).
5. Diffuser une note de version de 3 lignes : version, ce qui change, ce qu'il faut faire.

Les postes voient la nouvelle version au plus tard le lendemain (hook `pad-verifier-version`), ou tout de
suite avec `/pad:version maj`.

## 4. Liste de vérification avant publication
- [ ] `version` de `gemini-extension.json` augmentée ; tag = `v` + cette version ; entrée du CHANGELOG
      avec sa rubrique « À faire ».
- [ ] Chaque skill (`skills/<nom>/SKILL.md`) et chaque agent (`agents/<nom>.md`) a un en-tête avec `name`
      identique au nom du dossier ou du fichier, et une `description`.
- [ ] Aucun fichier de `modeles/` ne s'appelle `GEMINI.md`, `SKILL.md` ou `*.toml`.
- [ ] Dans les standards, les identifiants `F-xx` et `B-xx` restent uniques et ne sont jamais réutilisés.
- [ ] Aucune mention de l'ancien script d'installation hors CHANGELOG et section de migration du README.
- [ ] `hooks/hooks.json` : JSON valide, cinq hooks `pad-*`, commandes en `${extensionPath}${/}hooks${/}…`.
- [ ] Budgets respectés (section 8).

## 5. Tester sur un poste avant de taguer
Dans un dossier de test, pas sur le clone de travail :
1. Clone frais de la branche à publier dans `%USERPROFILE%\.gemini\extensions\kit-pad` (après avoir mis
   l'ancien de côté), relance de Gemini, `/extensions list`.
2. `/pad:verifier` dans un repo de test : aucun KO.
3. Une demande de fonctionnalité : cadrage déclenché, standard activé.
4. Demande de modifier un fichier protégé : refus « Fichier protégé ».
5. `/pad:version` : version attendue.

## 6. Compatibilité

| Version du kit | Version de Gemini CLI testée | Remarques |
|---|---|---|
| 1.0.0 | 0.71.1 | Extension reconnue par clone, `extensions validate` OK, hook `SessionStart` exécuté (testé hors poste client, sans modèle). Reste : voir `RECETTE.md`. |

## 7. Revenir à une version (côté développeur)
```
git -C "%USERPROFILE%\.gemini\extensions\kit-pad" checkout vX.Y.Z
```
Puis relancer Gemini. Revenir à la dernière version :
```
git -C "%USERPROFILE%\.gemini\extensions\kit-pad" checkout main
git -C "%USERPROFILE%\.gemini\extensions\kit-pad" pull
```

## 8. Budgets
- `GEMINI.md` de l'extension : 90 lignes maximum.
- Skills : corps de 60 à 120 lignes. **Exception déclarée** : `standards-front` et `standards-back`
  (≈ 195 lignes chacun), référence unique de leur partie.
- Contextes de projet : selon la section « Décrire un projet » du README.

## 9. Faire évoluer un standard
- Modifier la règle à sa place, sans changer son identifiant.
- Ne jamais réutiliser l'identifiant d'une règle supprimée (laisser un trou dans la numérotation).
- Ajouter une nouvelle règle en fin de section, avec le prochain numéro libre de la partie (`F-61`, `B-52`…),
  et mettre à jour la grille d'évaluation en fin de fichier.
- Signaler toute règle ajoutée, modifiée ou supprimée dans le CHANGELOG.
