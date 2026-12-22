# Leçon 9 — Types (objets) et modules

## Créer un type
Un type regroupe des données (les **champs**) et des actions (les **méthodes**), comme une classe en Java ou en C++ :
```
type Compte
    titulaire est un texte
    solde est un décimal valant 0

    fonction déposer prend montant décimal
        ajouter montant à solde
    fin
fin

c = nouveau Compte avec titulaire = "Ada"
c.déposer(100)                     # ou : déposer de c avec 100
écrire solde de c                  # ou : c.solde
écrire c                           # Compte(titulaire : Ada, solde : 100)
p = Point(1, 2)                    # création avec toutes les valeurs, dans l'ordre des champs
```
Les objets sont des **valeurs** : `b = a` crée une copie. Pour modifier un objet, utilise ses méthodes ou ses champs (`solde de c = 0`).

## Modules
Range des fonctions dans `outils.parle`, puis utilise-les ailleurs :
```
utiliser "outils"
```
Chaque module a ses propres variables globales : il ne peut pas toucher par erreur à celles de ton programme.

## La bibliothèque standard
| Module | Contenu |
|---|---|
| `maths` | pgcd, ppcm, est_premier, borner, convertir_echelle, arrondir, distance… |
| `textes` | commence_par, finit_par, inverser_texte, capitaliser, est_un_entier… |
| `listes` | plage, melanger, sans_doublons, mediane, ecart_type… |
| `temps` | Chronometre, Minuteur, formater_duree |
| `electronique` | Led, Bouton (anti-rebond), FiltreMoyenne, lm35_en_celsius… |

La liste complète est dans [docs/bibliotheque.md](../docs/bibliotheque.md).

## Exercice
Crée un type `Rectangle` (largeur, hauteur) avec les méthodes `aire`, `perimetre` et `est_carre`.
→ [solution](solutions/09_rectangle.parle)
