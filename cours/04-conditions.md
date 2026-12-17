# Leçon 4 — Conditions

```
si température est supérieur à 30 alors
    écrire : Il fait chaud
sinon si température est inférieur à 5 alors
    écrire : Il fait froid
sinon
    écrire : Il fait bon
fin
```
- Le bloc se termine par `fin`.
- `sinon si` et `sinon` sont facultatifs.
- Version sur une ligne : `si x est pair alors écrire : pair`. Dans ce cas, pas de `fin`.

## Comparaisons
| Phrase | Symbole |
|---|---|
| `est égal à` | `=` |
| `est différent de` / `n'est pas égal à` | `!=` |
| `est supérieur à` / `est plus grand que` | `>` |
| `est inférieur à` / `est plus petit que` | `<` |
| `est supérieur ou égal à` | `>=` |
| `est inférieur ou égal à` | `<=` |

Autres comparaisons :
- `est entre 1 et 10`, `est pair`, `est impair`
- `est un multiple de 3`, `est divisible par 3`
- `est vide`, `contient`, `ne contient pas`

## Combiner
`et`, `ou`, `non` :
```
si âge est supérieur ou égal à 18 et non (pays est égal à "US") alors ...
```

## Rigueur
Une condition doit être **vraie ou fausse** : `si x alors` est refusé si `x` est un nombre.
Il faut écrire précisément ce que tu veux : `si x est différent de 0 alors`.

## Exercice
Affiche la mention d'une note : Très bien (≥ 16), Bien (≥ 14), Assez bien (≥ 12), Passable (≥ 10), sinon Ajourné.
→ [solution](solutions/04_mention.parle)
