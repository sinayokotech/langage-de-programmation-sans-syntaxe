# Leçon 10 — Erreurs et rigueur

## Les erreurs de compilation
PARLE refuse de compiler tout ce qui est imprécis ou incohérent. Il indique la ligne et propose une correction :
```
✘ prog.parle:4: erreur : « totla » n'existe pas — tu voulais dire « total » ?
✘ prog.parle:7: erreur : précise l'unité de temps : « attendre 500 ms », « attendre 2 secondes »...
✘ prog.parle:9: erreur : impossible de comparer un texte et un entier
```
C'est une force : la plupart des bugs sont trouvés **avant** que le programme tourne.

## Les erreurs à l'exécution
Certaines erreurs ne se voient qu'en exécutant : division par zéro, élément inexistant, texte qui n'est pas un nombre…
Le programme s'arrête alors avec un message précis :
```
Erreur pendant l'exécution, ligne 12 : l'élément 5 n'existe pas (taille : 3)
```

## Vérifier ses hypothèses
```
vérifier montant est supérieur à 0 sinon "le montant doit être positif"
erreur "configuration invalide"          # déclenche une erreur toi-même
```

## Rattraper une erreur (sur PC)
```
essayer
    n = saisie en entier
sinon
    écrire : saisie invalide : {message d'erreur} (ligne {ligne de erreur})
    n = 0
fin
```
Sur une carte, `essayer` n'existe pas : les microcontrôleurs n'ont pas d'exceptions. Vérifie les valeurs avec `si` avant de les utiliser.

## Exercice
Écris `racine_sure(x)` qui refuse les nombres négatifs avec `vérifier`. Appelle-la sur 16, -4 et 2 en rattrapant l'erreur.
→ [solution](solutions/10_saisie_sure.parle)
