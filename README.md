<p align="center">
  <img src="https://raw.githubusercontent.com/sinayokotech/langage-de-programmation-sans-syntaxe/main/docs/images/logo.png" alt="Logo PARLE" width="240">
</p>

<h1 align="center">PARLE</h1>

<p align="center"><em>Un langage de programmation compilé qui s'écrit en français, du PC jusqu'au microcontrôleur.</em></p>

<p align="center">
  <a href="https://pypi.org/project/parle-langage/"><img src="https://img.shields.io/pypi/v/parle-langage" alt="version"></a>
  <a href="https://pypi.org/project/parle-langage/"><img src="https://img.shields.io/pypi/pyversions/parle-langage" alt="Python"></a>
  <a href="https://github.com/sinayokotech/langage-de-programmation-sans-syntaxe/actions/workflows/tests.yml"><img src="https://github.com/sinayokotech/langage-de-programmation-sans-syntaxe/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-green" alt="licence MIT"></a>
</p>

<p align="center">
  <a href="cours/README.md">Cours</a> ·
  <a href="docs/reference.md">Référence</a> ·
  <a href="docs/bibliotheque.md">Bibliothèque</a> ·
  <a href="exemples/">Exemples</a> ·
  <a href="docs/english.md">English</a>
</p>

PARLE est un langage compilé, typé et déterministe. Les programmes s'écrivent en phrases françaises **ou anglaises**, sans accolades ni points-virgules. Le compilateur les traduit en C++ puis en programme natif, pour PC ou pour cartes Arduino, ESP32, STM32 et Raspberry Pi Pico. Une phrase imprécise ne compile pas : le compilateur indique la ligne et propose une correction.

> **In English:** PARLE also reads English. Put `language english` on the first line and write `print`, `if … then … end`, `for i from 1 to 10`, `turn on the led`… The compiler produces exactly the same code as for French. See [docs/english.md](docs/english.md).

## Installation

```bash
pip install parle-langage
parle lancer bonjour.parle
```

Il faut aussi un compilateur C++ (g++ ou clang++) : voir [installation](docs/installation.md).

<p align="center">
  <img src="https://raw.githubusercontent.com/sinayokotech/langage-de-programmation-sans-syntaxe/main/docs/images/demo.svg" alt="Démo dans le terminal" width="100%">
</p>

## À quoi ça ressemble

```
fonction est_premier prend n entier renvoie booléen
    si n est inférieur à 2 alors retourner faux
    pour d de 2 à n
        si d fois d est supérieur à n alors sortir
        si n est un multiple de d alors retourner faux
    fin
    retourner vrai
fin

premiers = liste vide de entiers
pour n de 1 à 50
    si est_premier(n) alors ajouter n à premiers
fin
écrire : Nombres premiers : {premiers}
```

```
# Le même langage sur une carte électronique
utiliser "electronique"
port série à 115200 bauds
broche 5 en sortie

toutes les 1 seconde
    température = lm35_en_celsius(lire broche A0)
    écrire : température : {température} °C
    si température est supérieur à 50 alors allumer broche 5
    sinon éteindre broche 5
fin
```

## En anglais aussi

Le même langage s'écrit en anglais : il suffit de mettre `language english` sur la 1re ligne.

```
language english
for i from 1 to 15
    if i is a multiple of 15 then print: FizzBuzz
    else if i is a multiple of 3 then print: Fizz
    else if i is a multiple of 5 then print: Buzz
    else print i
end
```

Les deux langues donnent **exactement le même programme** : la suite de tests compile des versions française et anglaise des mêmes exemples et vérifie que le code produit est identique. Le vocabulaire complet est dans [docs/english.md](docs/english.md).

## Pourquoi PARLE ?
- **Pas de syntaxe cryptique** : pas d'accolades, de points-virgules ni de `printf`. On écrit ce qu'on veut faire.
- **Rigoureux** : typage statique, aucune conversion avec perte implicite, aucune devinette. Ce qui est imprécis ne compile pas :
  ```
  ✘ prog.parle:4: erreur : précise l'unité de temps : « attendre 500 ms », « attendre 2 secondes »...
  ✘ prog.parle:7: erreur : « totla » n'existe pas — tu voulais dire « total » ?
  ✘ prog.parle:9: erreur : la valeur rangée doit être un entier, mais c'est un décimal (utilise « arrondi de ... »)
  ```
- **Déterministe** : la même phrase donne toujours le même programme. Pas d'IA dans le compilateur.
- **Rapide** : PARLE est traduit en C++ puis compilé en code natif.
- **Du PC à l'embarqué** : le même langage pour un script, un jeu, un traitement de fichiers ou un microcontrôleur, avec la simulation des broches sur PC.
- **Ouvert** : un bloc `code C++` donne accès à toutes les bibliothèques Arduino et au matériel.

## Installer (détails)
```bash
pip install parle-langage        # ou, depuis ce dossier : pip install .
```
Il faut aussi un compilateur C++ (g++, clang++ ou MinGW). Détails par système dans **[docs/installation.md](docs/installation.md)**.

## Utiliser
```bash
parle lancer   programme.parle                     # compiler + exécuter
parle compiler programme.parle -o programme        # créer un exécutable natif
parle verifier programme.parle                     # vérifier (PC et carte)
parle carte    programme.parle --carte uno --port COM3     # téléverser sur une carte
parle traduire programme.parle --cible carte       # voir le C++ généré
```

## Apprendre
| Ressource | Pour qui |
|---|---|
| **[Cours en 12 leçons](cours/README.md)**, avec exercices et corrigés | débutants, élèves, enseignants |
| **[Référence du langage](docs/reference.md)** | toute la syntaxe, en tableaux |
| **[Bibliothèque standard](docs/bibliotheque.md)** | maths, textes, listes, temps, électronique |
| **[Grammaire formelle](docs/grammaire.md)** | spécification précise (EBNF + règles de typage) |
| **[Exemples](exemples/)** | 13 programmes, du hello world à la station de mesure |

## Ce que contient le langage
| Domaine | Contenu |
|---|---|
| Types | entier, décimal, texte (UTF-8), booléen, listes, dictionnaires, types personnalisés avec méthodes |
| Contrôle | si / sinon si / sinon, tant que, pour, pour chaque, répéter, sortir, continuer |
| Fonctions | paramètres et type de retour typés, récursivité, variables locales |
| Erreurs | erreurs de compilation précises, `vérifier`, `erreur`, `essayer … sinon` (PC), erreurs d'exécution avec numéro de ligne |
| Entrées / sorties | `écrire`, `demander` (avec contrôle de la saisie), fichiers |
| Modules | `utiliser "maths"`, tes propres modules, variables isolées par fichier |
| Embarqué | broches, PWM, analogique, son, interruptions, tâches périodiques sans blocage, port série |
| Interopérabilité | `utiliser la bibliothèque "Servo.h"`, blocs `code C++` |

## Cartes prises en charge
Arduino Uno, Nano, Mega et Leonardo · ESP32 · ESP8266 · STM32 (Nucleo, Blue Pill, Black Pill, via STM32duino) · Raspberry Pi Pico.
La compilation pour Arduino Uno (ATmega328P) est testée avec avr-gcc et exécutée dans l'émulateur simavr.

## Éditeur
Coloration syntaxique pour VS Code : voir [editeurs/vscode](editeurs/vscode/).

## Tests
```bash
python3 tests/lancer_tests.py
```
La suite vérifie les résultats de programmes, les messages d'erreur, la compilation de tous les exemples et corrigés, et que chaque programme anglais donne le même code que sa version française.

## Contribuer
Voir [CONTRIBUER.md](CONTRIBUER.md). Licence [MIT](LICENSE).
