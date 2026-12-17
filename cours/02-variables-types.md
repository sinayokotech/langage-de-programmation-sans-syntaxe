# Leçon 2 — Variables et types

Une **variable** est une boîte avec un nom, qui contient une valeur.
```
âge = 36
prénom = "Ada"
taille = 1.68
majeur = vrai
```
On peut aussi écrire `âge vaut 36`, `mettre 36 dans âge` ou `âge devient 36`.

## Les types
Chaque variable a un **type**, fixé à sa création :

| Type | Valeurs |
|---|---|
| `entier` | `36`, `-5`, `0xFF` |
| `décimal` | `1.68`, `-0.5` |
| `texte` | `"Ada"` |
| `booléen` | `vrai`, `faux` |

PARLE est **rigoureux** : on ne range pas un texte dans une variable entière.
```
âge = 36
âge = "trente-six"
✘ erreur : la valeur rangée doit être un entier, mais c'est un texte
```

## Déclarer sans valeur
```
compteur est un entier            # vaut 0
seuil est un décimal valant 2.5
nom est un texte                  # vaut ""
```

## Afficher des variables
Dans `écrire :`, les accolades `{ }` insèrent une valeur :
```
écrire : {prénom} a {âge} ans
```
Sans les deux-points, `écrire` affiche des valeurs, séparées par un espace :
```
écrire prénom, âge
```

## Constantes
```
constante VITESSE_MAX = 130
```
Une constante ne peut plus changer. Le compilateur refuse `VITESSE_MAX = 150`.

## Exercice
Crée une fiche avec un prénom, un âge, une taille et un booléen « étudiant(e) », puis affiche-la sur une ligne.
→ [solution](solutions/02_fiche.parle)
