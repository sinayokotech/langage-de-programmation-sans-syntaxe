# Installer PARLE

PARLE a besoin de deux choses :
1. **Python 3.8 ou plus récent**, qui fait tourner le compilateur ;
2. **un compilateur C++**, qui produit le programme final.

## Linux (Ubuntu, Debian…)
```bash
sudo apt install python3-pip g++
pip install parle-langage
parle --version
```

## Windows
1. Installe Python depuis https://www.python.org (coche « Add Python to PATH »).
2. Installe un compilateur C++ : [MSYS2](https://www.msys2.org), puis dans le terminal MSYS2 : `pacman -S mingw-w64-ucrt-x86_64-gcc`.
   Ajoute ensuite `C:\msys64\ucrt64\bin` à la variable PATH.
3. Dans un terminal : `pip install parle-langage`, puis `parle --version`.

## macOS
```bash
xcode-select --install
pip3 install parle-langage
```

## Depuis le code source
```bash
git clone <adresse du dépôt> parle
cd parle
pip install .
python3 tests/lancer_tests.py     # vérifie que tout fonctionne
```

## Pour les cartes électroniques
- **Arduino Uno / Nano / Mega** : installe [arduino-cli](https://arduino.github.io/arduino-cli/) puis `arduino-cli core install arduino:avr`.
- **ESP32** : `arduino-cli core install esp32:esp32` (après avoir ajouté l'URL des cartes ESP32 dans la configuration d'arduino-cli).
- **STM32** : ajoute l'URL `https://github.com/stm32duino/BoardManagerFiles/raw/main/package_stmicroelectronics_index.json`, puis `arduino-cli core install STMicroelectronics:stm32`.

Ensuite :
```bash
parle carte mon_programme.parle --carte uno --port COM3
```
Sans arduino-cli, `parle carte mon_programme.parle` crée un sketch `.ino`, que tu peux ouvrir et téléverser avec l'IDE Arduino.

## Éditeur
Une extension VS Code (coloration syntaxique) est fournie dans `editeurs/vscode/`. Voir son README.
