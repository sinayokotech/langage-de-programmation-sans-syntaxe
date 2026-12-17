# Leçon 3 — Calculs

| En mots | En symbole | Exemple | Résultat |
|---|---|---|---|
| `plus` | `+` | `7 plus 2` | 9 |
| `moins` | `-` | `7 moins 2` | 5 |
| `fois` | `*` | `7 fois 2` | 14 |
| `divisé par` | `/` | `7 divisé par 2` | 3.5 (toujours un décimal) |
| `divisé entièrement par` | | `7 divisé entièrement par 2` | 3 (entier) |
| `modulo` | `%` | `7 modulo 2` | 1 (reste) |
| `puissance` | `^` | `2 puissance 10` | 1024 |

Les priorités sont celles des maths : `2 plus 3 fois 4` vaut 14. Utilise des parenthèses au besoin : `(2 plus 3) fois 4`.

## Fonctions mathématiques
`racine de`, `carré de`, `cube de`, `valeur absolue de`, `arrondi de`, `partie entière de`, `factorielle de`,
`sinus de`, `cosinus de`, `tangente de`, `logarithme de`, `exponentielle de`, `pi`, `au hasard entre 1 et 6`.
```
calculer : racine de 2
écrire : un dé : {au hasard entre 1 et 6}
```
`racine de x plus 1` signifie (racine de x) plus 1. Pour la racine de (x plus 1), mets des parenthèses.

## Entiers et décimaux
Un entier devient un décimal automatiquement. L'inverse doit être **demandé**, car on perd la partie après la virgule :
```
n est un entier
n = 7.8                  ✘ erreur : utilise « arrondi de ... » ou « partie entière de ... »
n = arrondi de 7.8       # 8
```

## Conversions
`x en texte`, `"42" en entier`, `"3,5" en décimal`.

## Exercices
1. Convertis 37,5 °C en Fahrenheit (F = C × 9 / 5 + 32).
2. Convertis 3725 secondes en heures, minutes et secondes.
→ [solution](solutions/03_conversion.parle)
