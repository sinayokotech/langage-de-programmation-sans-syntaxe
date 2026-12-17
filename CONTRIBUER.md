# Contribuer à PARLE

Merci de vouloir améliorer PARLE !

## Organisation du code
| Dossier | Contenu |
|---|---|
| `parle/compilateur.py` | analyse des phrases → arbre → vérification des types → C++ |
| `parle/runtime.hpp` | bibliothèque C++ incluse dans chaque programme (textes, listes, dictionnaires, erreurs, simulation des broches) |
| `parle/biblio/` | bibliothèque standard, écrite en PARLE |
| `tests/` | tests automatiques |
| `cours/`, `docs/` | apprentissage et documentation |
| `editeurs/vscode/` | extension VS Code |

## Règles du langage à respecter
1. **Déterministe** : une phrase donne toujours le même programme.
2. **Rigoureux** : en cas de doute, c'est une erreur de compilation claire, jamais une devinette.
3. **Messages en français**, avec une proposition de correction.
4. Tout ce qui marche sur PC doit marcher sur carte, ou être refusé à la compilation avec une explication.

## Avant de proposer une modification
```bash
python3 tests/lancer_tests.py              # tous les tests doivent passer
python3 outils/generer_doc_biblio.py       # si tu as modifié la bibliothèque standard
```
Ajoute un test pour chaque nouvelle fonctionnalité :
- `tests/tN.parle` avec la sortie attendue dans `tests/tN.attendu` ;
- ou `tests/erreurs/eN.parle`, dont la première ligne est `# attendu : morceau du message d'erreur`.

Pour vérifier la compilation sur un vrai microcontrôleur (Arduino Uno) sans carte :
```bash
git clone https://github.com/arduino/ArduinoCore-avr
sudo apt install gcc-avr avr-libc simavr
tests/compiler_uno.sh programme.parle ArduinoCore-avr
simavr -m atmega328p -f 16000000 programme.hex      # exécute dans un émulateur
```
