# Leçon 12 — Électronique avancée

## Faire plusieurs choses à la fois : `toutes les`
`attendre` bloque tout le programme. Pour mener plusieurs actions en parallèle, utilise des tâches périodiques :
```
toutes les 1 seconde
    écrire : température {lire broche A0}
fin

toutes les 250 ms
    basculer la led
fin
```
Chaque tâche s'exécute à son rythme, sans bloquer les autres.

## Interruptions : réagir instantanément
```
appuis = 0
quand broche 2 passe à bas
    augmenter appuis
fin
```
Les fronts possibles sont `passe à bas`, `passe à haut` et `change`. Les variables modifiées dans une interruption sont automatiquement déclarées `volatile`.

## La bibliothèque `electronique`
```
utiliser "electronique"
poussoir = nouveau Bouton avec numero = 2
poussoir.preparer()
lampe = nouveau Led avec numero = 9
lampe.preparer()
répéter toujours
    si poussoir.vient_d_etre_appuye() alors lampe.basculer_led()    # anti-rebond inclus
fin
```

## Accès direct au matériel : C++
Pour une bibliothèque Arduino ou un registre du microcontrôleur :
```
utiliser la bibliothèque "Servo.h"
code C++ global
Servo moteur;
fin
code C++
moteur.attach(9);
moteur.write(v_angle);          # la variable PARLE « angle » s'appelle v_angle
fin
```

## Port série
`port série à 115200 bauds` (9600 par défaut). `écrire` envoie le texte sur le moniteur série.

## Exercice
Veilleuse : une photorésistance sur A0 est lue toutes les 100 ms et lissée avec `FiltreMoyenne`. Chaque seconde, la LED (broche 9) s'allume s'il fait sombre (moyenne < 300).
→ [solution](solutions/12_veilleuse.parle)
