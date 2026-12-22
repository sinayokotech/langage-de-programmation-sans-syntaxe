# Leçon 6 — Fonctions

Une fonction est un morceau de programme avec un nom, qu'on peut réutiliser.
```
fonction aire_cercle prend rayon décimal renvoie décimal
    retourner pi fois carré de rayon
fin

fonction saluer prend nom texte
    écrire : Bonjour {nom} !
fin

écrire aire_cercle(2)
saluer("Ada")
```

## Les règles (rigoureuses)
- Chaque paramètre a un **type** : `prend x entier, y entier`.
- `renvoie TYPE` indique ce que la fonction rend. Sans `renvoie`, elle ne rend rien.
- Le compilateur vérifie le nombre et le type des valeurs à chaque appel.
- Une fonction qui doit renvoyer une valeur mais se termine sans `retourner` provoque une erreur.
- Les variables créées dans une fonction lui sont **locales**.

## Différentes façons d'appeler
```
écrire aire_cercle(2)              # parenthèses
écrire aire_cercle de 2            # « de » pour un seul paramètre
appeler saluer avec "Linus"        # « avec »
```

## Récursivité
Une fonction peut s'appeler elle-même :
```
fonction factorielle_rec prend n entier renvoie entier
    si n est inférieur ou égal à 1 alors retourner 1
    retourner n fois factorielle_rec(n moins 1)
fin
```

## Exercices
1. `maximum3(x, y, z)` renvoie le plus grand de trois entiers.
2. `est_bissextile(année)` : une année est bissextile si elle est divisible par 4 mais pas par 100, ou si elle est divisible par 400.
→ [solution](solutions/06_fonctions.parle)
