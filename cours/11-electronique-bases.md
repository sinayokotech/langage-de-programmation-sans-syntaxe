# Leçon 11 — Électronique : premiers montages

PARLE compile pour **Arduino (Uno, Nano, Mega), ESP32, ESP8266, STM32, Raspberry Pi Pico**.
Sur PC, les broches sont **simulées** : tu peux tester avant de téléverser.

## Sortie : allumer une LED
```
mettre la led en sortie             # LED intégrée à la carte
répéter toujours
    allumer la led
    attendre 500 ms
    éteindre la led
    attendre 500 ms
fin
```
- `broche 9 en sortie`, `allumer broche 9`, `éteindre broche 9`, `basculer broche 9`
- `écrire 128 sur broche 9` règle l'intensité en PWM (0 à 255).
- **L'unité de temps est obligatoire** : `ms`, `secondes`, `minutes` ou `microsecondes`.

## Entrée : lire un bouton ou un capteur
```
broche 2 en entrée avec pullup          # bouton entre la broche 2 et la masse
si lire broche 2 est égal à bas alors écrire : appuyé
v = lire broche A0                      # capteur analogique : 0 à 1023
```

## Son
```
jouer note 440 sur broche 8 pendant 200 ms
```

## Noms de broches
`13`, `A0`, `PA5` (STM32), `la led`, ou une variable entière : `rouge = 9` puis `allumer broche rouge`.

## Téléverser
```bash
parle carte montage.parle --carte uno --port COM3
parle carte montage.parle --carte nucleo --port /dev/ttyACM0     # STM32
```
(il faut arduino-cli ; sinon, ouvre le `.ino` créé dans l'IDE Arduino)

## Exercice
Feu piéton : le feu des voitures (broche 3) est allumé. Quand on appuie sur le bouton (broche 2), le feu piéton (broche 4) s'allume 5 secondes.
→ [solution](solutions/11_feu_pieton.parle)
