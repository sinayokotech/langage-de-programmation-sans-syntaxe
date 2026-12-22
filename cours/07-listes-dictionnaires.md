# Leçon 7 — Listes et dictionnaires

## Listes
```
notes = [12, 15, 9]
ajouter 18 à notes
écrire notes[1]                     # 12 : les positions commencent à 1
écrire élément 2 de notes           # 15
élément 2 de notes = 16
retirer élément 1 de notes
insérer 7 à la position 1 dans notes
trier notes
trier notes dans l'ordre décroissant
écrire taille de notes, somme de notes, moyenne de notes, maximum de notes
si notes contient 18 alors écrire : il y a un 18
vide = liste vide de textes
```
Une liste contient des éléments **d'un seul type**. Demander un élément qui n'existe pas arrête le programme avec un message clair.

## Dictionnaires
Un dictionnaire associe des **clés** à des **valeurs** :
```
âges = dictionnaire de "Ada" vers 36, "Linus" vers 54
âges["Grace"] = 85               # ajoute ou modifie
écrire âges["Ada"]
si âges contient "Linus" alors écrire : Linus est là
retirer clé "Linus" de âges
écrire clés de âges, valeurs de âges
pour chaque nom dans âges
    écrire : {nom} : {âges[nom]}
fin
compte est un dictionnaire de textes vers entiers
ajouter 1 à compte["chat"]       # une clé absente part de 0
```

## Exercice
À partir de `dictionnaire de "Ada" vers 17, "Linus" vers 9, "Grace" vers 14` :
1. Affiche la liste triée des élèves reçus (note ≥ 10).
2. Affiche la moyenne.

→ [solution](solutions/07_notes.parle)
