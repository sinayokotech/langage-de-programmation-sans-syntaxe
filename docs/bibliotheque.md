# Bibliothèque standard PARLE

Document généré automatiquement à partir de `parle/biblio/` (`python3 outils/generer_doc_biblio.py`).

S'utilise avec `utiliser "nom_du_module"`.

## Module `electronique`

```
utiliser "electronique"
```

### Type `Led`

LED sur une broche
```
rouge = nouveau Led avec numero = 9
rouge.preparer() / rouge.allumer_led() / rouge.clignoter(3, 200)
```

- champ `numero est un entier valant 13`

- méthode `preparer`
- méthode `allumer_led`
- méthode `eteindre_led`
- méthode `basculer_led`
- méthode `regler_luminosite prend niveau entier`
- méthode `clignoter prend fois_ entier, duree_ms entier`

### Type `Bouton`

```
Bouton poussoir câblé entre la broche et la masse (pullup interne), avec anti-rebond
b = nouveau Bouton avec numero = 2
b.preparer()
si b.vient_d_etre_appuye() alors ...
```

- champ `numero est un entier valant 2`
- champ `anti_rebond_ms est un entier valant 30`
- champ `etat_stable est un entier valant 1`
- champ `dernier_brut est un entier valant 1`
- champ `dernier_changement est un entier`

- méthode `preparer`
- méthode `est_appuye renvoie booléen`
- méthode `vient_d_etre_appuye renvoie booléen`

### Type `FiltreMoyenne`

Moyenne glissante pour lisser un capteur
```
f = nouveau FiltreMoyenne avec taille_max = 10
f.ajouter_mesure(lire broche A0) / écrire f.moyenne_filtree()
```

- champ `taille_max est un entier valant 10`
- champ `valeurs est une liste de entiers`

- méthode `ajouter_mesure prend v entier`
- méthode `moyenne_filtree renvoie décimal`

### `en_volts prend lecture entier, tension_ref décimal renvoie décimal`

```
Lecture analogique (0..1023) -> tension en volts
```

### `lm35_en_celsius prend lecture entier renvoie décimal`

```
Capteur de température LM35 (10 mV/°C) alimenté en 5 V
```

### `en_pourcentage prend lecture entier renvoie entier`

```
Lecture analogique (0..1023) -> pourcentage (0..100)
```


## Module `listes`

```
utiliser "listes"
```

### `plage prend depart entier, arrivee entier renvoie liste de entiers`

```
Liste des entiers de depart à arrivee : plage(1, 5) = [1, 2, 3, 4, 5]
```

### `melanger prend l liste de entiers renvoie liste de entiers`

```
Mélange (algorithme de Fisher-Yates)
```

### `sans_doublons prend l liste de entiers renvoie liste de entiers`

### `compter prend l liste de entiers, v entier renvoie entier`

### `mediane prend l liste de décimaux renvoie décimal`

```
Médiane (accepte aussi une liste d'entiers)
```

### `ecart_type prend l liste de décimaux renvoie décimal`

```
Écart-type (population)
```

### `debut_de_liste prend l liste de entiers, n entier renvoie liste de entiers`

Les n premiers éléments


## Module `maths`

```
utiliser "maths"
```

### `pgcd prend x entier, y entier renvoie entier`

```
Plus grand commun diviseur (algorithme d'Euclide)
```

### `ppcm prend x entier, y entier renvoie entier`

Plus petit commun multiple

### `est_premier prend n entier renvoie booléen`

Vrai si n est un nombre premier

### `signe prend x décimal renvoie entier`

-1, 0 ou 1 selon le signe

### `borner prend x décimal, mini décimal, maxi décimal renvoie décimal`

Ramène x dans l'intervalle [mini, maxi]

### `borner_entier prend x entier, mini entier, maxi entier renvoie entier`

Même chose pour les entiers

### `convertir_echelle prend x décimal, de_min décimal, de_max décimal, vers_min décimal, vers_max décimal renvoie décimal`

```
Change d'échelle (comme map() en Arduino) : convertir_echelle(512, 0, 1023, 0, 100) = 50.05
```

### `degres_vers_radians prend angle décimal renvoie décimal`

### `radians_vers_degres prend angle décimal renvoie décimal`

### `arrondir prend x décimal, decimales entier renvoie décimal`

```
Arrondi à un nombre de décimales : arrondir(3.14159, 2) = 3.14
```

### `distance prend x1 décimal, y1 décimal, x2 décimal, y2 décimal renvoie décimal`

Distance entre deux points du plan

### `presque_egal prend x décimal, y décimal, tolerance décimal renvoie booléen`

Vrai si deux décimaux sont égaux à une tolérance près


## Module `temps`

```
utiliser "temps"
```

### Type `Chronometre`

```
Chronomètre :   c est un Chronometre / c.demarrer() / écrire c.ecoule_ms()
```

- champ `depart est un entier`

- méthode `demarrer`
- méthode `ecoule_ms renvoie entier`
- méthode `ecoule_secondes renvoie décimal`

### Type `Minuteur`

```
Minuteur non bloquant (pour faire plusieurs choses en même temps sur une carte)
m = nouveau Minuteur avec periode_ms = 500
si m.est_ecoule() alors ...
```

- champ `periode_ms est un entier valant 1000`
- champ `dernier est un entier`

- méthode `est_ecoule renvoie booléen`
- méthode `relancer`

### `formater_duree prend ms entier renvoie texte`

```
formater_duree(75500) = "1 min 15 s"
```


## Module `textes`

```
utiliser "textes"
```

### `commence_par prend t texte, prefixe texte renvoie booléen`

### `finit_par prend t texte, suffixe texte renvoie booléen`

### `inverser_texte prend t texte renvoie texte`

### `compter_dans prend t texte, motif texte renvoie entier`

```
Nombre d'apparitions (sans chevauchement) de motif dans t
```

### `repeter_texte prend t texte, fois_ entier renvoie texte`

### `est_un_entier prend t texte renvoie booléen`

```
Vrai si le texte représente un entier ("42", "-7")
```

### `completer_gauche prend t texte, longueur entier, remplissage texte renvoie texte`

```
Complète à gauche : completer_gauche("7", 3, "0") = "007"
```

### `capitaliser prend t texte renvoie texte`

Première lettre en majuscule

### `est_palindrome prend t texte renvoie booléen`

