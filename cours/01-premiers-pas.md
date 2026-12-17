# Leçon 1 — Premiers pas

## Installer
```bash
pip install parle-langage        # ou, depuis le dossier du projet : pip install .
parle --version
```
Il faut aussi un compilateur C++ : `g++` sous Linux, MSYS2 ou MinGW sous Windows, `xcode-select --install` sous Mac.
PARLE traduit ton programme en C++, puis le C++ en programme natif rapide.

## Ton premier programme
Crée un fichier `bonjour.parle` :
```
écrire : Bonjour le monde
```
Puis lance-le :
```bash
parle lancer bonjour.parle
```

## Ce qu'il faut retenir
- **Une phrase par ligne.**
- `écrire :` suivi d'un texte affiche ce texte tel quel.
- Les accents et les majuscules sont facultatifs : `ecrire` marche aussi.
- Un commentaire commence par `#` et est ignoré :
```
# ceci est un commentaire
écrire : Bonjour   # commentaire en fin de ligne
```

## Les commandes de base
| Commande | Effet |
|---|---|
| `parle lancer f.parle` | compile puis exécute |
| `parle verifier f.parle` | vérifie sans exécuter |
| `parle compiler f.parle -o prog` | crée un exécutable que tu peux distribuer |
| `parle traduire f.parle` | montre le C++ généré (pour les curieux) |

## Exercice
1. Écris un programme qui se présente sur deux lignes : ton prénom, puis « J'apprends le langage PARLE. ».
   → [solution](solutions/01_presentation.parle)
