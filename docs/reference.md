# Référence du langage PARLE 1.0

**Règles générales**
- Une phrase par ligne. Un bloc (si, boucle, fonction, type) se termine par `fin`.
- Les accents et les majuscules sont facultatifs : `écrire` = `ecrire` = `Écrire`.
- Les articles sont ignorés : `le`, `la`, `les`, `l'`, `un`, `une`. On peut écrire naturellement : « ajouter la note à la liste ».
- Commentaires : `# ...`, `// ...` ou une ligne `note : ...`.
- Langue : français par défaut. Avec `language english` en 1re ligne, le fichier s'écrit en anglais (voir [english.md](english.md)).
- Les symboles `+ - * / % = < > <= >= != ( ) [ ]` sont **acceptés en option** pour ceux qui préfèrent.

## 1. Types

| Type | Exemples de valeurs |
|---|---|
| `entier` | `42`, `-7`, `0xFF`, `0b1010`, `1_000_000` |
| `décimal` | `3.14`, `-0.5` |
| `texte` | `"Bonjour"`, `"Total : {x} €"` (les `{ }` insèrent une valeur) |
| `booléen` | `vrai`, `faux` |
| `liste de T` | `[1, 2, 3]`, `liste de 1, 2, 3`, `liste vide de textes` |
| `dictionnaire de K vers V` | `dictionnaire de "Ada" vers 36`, `dictionnaire vide de textes vers entiers` |
| un type à toi | `Point(1, 2)`, `nouveau Point avec x = 1, y = 2` |

Le type d'une variable est fixé à sa création. Un entier se range dans un décimal, mais **jamais l'inverse sans le dire** (`arrondi de`, `partie entière de`).

## 2. Variables
```
x = 5                         # crée un entier
prix vaut 19.99               # crée un décimal
nom devient "Ada"
mettre 10 dans y
compteur est un entier                  # vaut 0
seuil est un décimal valant 2.5
noms est une liste de textes
constante MAXIMUM = 100                 # ne peut plus changer

ajouter 2 à x        retirer 1 de x        augmenter x        augmenter x de 5
diminuer x           multiplier x par 3    diviser prix par 2     x augmente de 4
```
Les variables créées hors des fonctions sont **globales**.

## 3. Afficher, demander
```
écrire : Bonjour le monde                    # texte brut (après les deux-points)
écrire : J'ai {âge} ans, l'an prochain {âge plus 1}
écrire x                                     # une valeur
écrire "Total :", total                      # plusieurs valeurs séparées par un espace
écrire sans retour "Chargement..."
calculer : racine de 2
calculer : prix fois 3 dans total

demander un entier "Ton âge ? " dans âge     # redemande tant que ce n'est pas un entier
demander un décimal "Taille ? " dans taille
demander un texte "Nom ? " dans nom
demander un booléen "Continuer ? " dans ok   # oui / non
ligne = lire ligne
```

## 4. Calculs
| PARLE | Symbole |
|---|---|
| `a plus b`, `a moins b`, `a fois b` | `+ - *` |
| `a divisé par b` (résultat décimal) | `/` |
| `a divisé entièrement par b` (entier) | |
| `a modulo b` | `%` |
| `a puissance b` | `^` ou `**` |

Fonctions : `racine de`, `carré de`, `cube de`, `valeur absolue de`, `arrondi de`, `partie entière de`, `factorielle de`,
`sinus de`, `cosinus de`, `tangente de`, `logarithme de`, `exponentielle de`, `pi`,
`au hasard entre 1 et 6`, `plus grand entre a et b`, `plus petit entre a et b`, `temps écoulé` (en ms).

Priorité : `racine de x plus 1` = (racine de x) plus 1. Utilise des parenthèses pour le reste : `racine de (x plus 1)`.

Conversions : `x en texte`, `"42" en entier`, `"3,5" en décimal`, `"oui" en booléen`.
Une conversion impossible arrête le programme avec un message clair.

## 5. Conditions
```
si x est supérieur à 10 alors
    ...
sinon si x est égal à 10 alors
    ...
sinon
    ...
fin

si x est pair alors écrire : pair          # version sur une ligne (sans fin)
sinon écrire : impair
```
Comparaisons :
- `est égal à`, `est différent de`, `n'est pas égal à`
- `est supérieur à`, `est inférieur à`, `est supérieur ou égal à`, `est inférieur ou égal à`
- `est plus grand que`, `est plus petit que`
- `est entre 1 et 10`, `est pair`, `est impair`, `est un multiple de 3`, `est divisible par 3`
- `est vide`, `contient`, `ne contient pas`, `est vrai`, `est faux`
- en symboles : `= == != < > <= >=`

Logique : `et`, `ou`, `non`.

## 6. Boucles
```
répéter 10 fois ... fin
pour i de 1 à 10 ... fin
pour i de 10 à 0 pas de -2 ... fin
pour chaque note dans notes ... fin
pour chaque lettre dans "bonjour" ... fin
tant que x est inférieur à 100 ... fin
répéter toujours ... fin
sortir                 # quitte la boucle
continuer              # passe au tour suivant
```

## 7. Fonctions
```
fonction aire prend largeur décimal, hauteur décimal renvoie décimal
    retourner largeur fois hauteur
fin

fonction saluer prend nom texte
    écrire : Bonjour {nom}
fin

fonction fibo(n entier) renvoie entier       # syntaxe courte acceptée
    si n < 2 alors retourner n
    retourner fibo(n moins 1) plus fibo(n moins 2)
fin

écrire aire(2, 3.5)
saluer("Ada")
appeler saluer avec "Linus"
```
Les paramètres et le type renvoyé sont obligatoires et vérifiés. La récursivité est autorisée.
Une fonction qui se termine sans `retourner` alors qu'elle doit renvoyer une valeur provoque une erreur claire.

## 8. Types (objets, comme les classes)
```
type Robot
    nom est un texte
    vitesse est un entier valant 10
    position est un Point
    fonction accélérer prend delta entier
        ajouter delta à vitesse
    fin
fin

r = nouveau Robot avec nom = "R2"
r.accélérer(5)                     # ou : accélérer de r avec 5
écrire : {nom de r} roule à {vitesse de r}     # ou : r.vitesse
x de position de r = 3
écrire r                           # Robot(nom : R2, vitesse : 15, ...)
```
Les objets sont copiés quand on les range ou qu'on les passe à une fonction. Pour modifier un objet, utilise ses fonctions (méthodes).

## 9. Listes
```
notes = [12, 15, 9]
ajouter 18 à notes                 retirer élément 1 de notes        retirer 15 de notes
insérer 7 à la position 2 dans notes                 vider notes
trier notes                        trier notes dans l'ordre décroissant
trier robots par vitesse           inverser notes
écrire élément 2 de notes          écrire notes[2]           # les positions commencent à 1
élément 2 de notes = 20
taille de notes, somme de notes, moyenne de notes, minimum de notes, maximum de notes
premier élément de notes, dernier élément de notes, position de 9 dans notes
notes contient 15
matrice = [[1, 2], [3, 4]]         écrire matrice[2][1]
```
Lire un élément qui n'existe pas arrête le programme : `l'élément 5 n'existe pas (taille : 3)`.

## 10. Textes
```
"Bonjour " plus nom           taille de t           majuscules de t       minuscules de t
caractère 1 de t              morceau de t de 2 à 5      t contient "abc"      position de "abc" dans t
découper t par ","            joindre mots avec ", "     remplacer "a" par "b" dans t
lignes de t                   nettoyer de t (enlève les espaces au début et à la fin)
```
Les textes sont en UTF-8 : `taille de "été"` vaut 3.

## 10 bis. Dictionnaires
```
âges = dictionnaire de "Ada" vers 36, "Linus" vers 54
âges["Grace"] = 85                    élément "Ada" de âges = 37
écrire âges["Ada"]                    # clé absente en lecture → erreur claire
ajouter 1 à compte["chat"]            # clé absente en écriture → créée avec la valeur par défaut
retirer clé "Linus" de âges           vider âges
âges contient "Ada"                   taille de âges      âges est vide
clés de âges                          valeurs de âges
pour chaque nom dans âges ... fin     # parcourt les clés dans l'ordre d'insertion
```
Clés : `entier` ou `texte`. Valeurs : n'importe quel type, y compris les listes et les dictionnaires.

## 11. Fichiers (PC)
```
écrire "contenu" dans le fichier "data.txt"
ajouter "une ligne\n" au fichier "journal.txt"
contenu = lire fichier "data.txt"
si fichier "data.txt" existe alors ...
```

## 12. Erreurs et vérifications
```
vérifier montant est supérieur à 0 sinon "le montant doit être positif"
erreur "configuration invalide"
arrêter le programme

essayer                                  # PC uniquement
    n = saisie en entier
sinon
    écrire : {message d'erreur} (ligne {ligne de erreur})
fin
```
Toutes les erreurs d'exécution (division par zéro, élément ou clé absents, conversion impossible, `erreur`, `vérifier`) peuvent être rattrapées par `essayer`.
Sur carte, `essayer` est refusé à la compilation (pas d'exceptions sur microcontrôleur) : une erreur affiche son message sur le port série et arrête le programme.

## 13. Électronique embarquée
| PARLE | Effet (C++ Arduino généré) |
|---|---|
| `broche 13 en sortie` / `mettre la led en sortie` | `pinMode(13, OUTPUT)` |
| `broche 2 en entrée avec pullup` | `pinMode(2, INPUT_PULLUP)` |
| `allumer broche 13` / `éteindre la led` / `basculer broche 13` | `digitalWrite(...)` |
| `écrire 128 sur broche 9` | `analogWrite(9, 128)` (PWM) |
| `écrire haut sur broche 7` | `digitalWrite(7, HIGH)` |
| `v = lire broche A0` / `lire broche 2 dans b` | `analogRead` (broches A0, A1...) / `digitalRead` |
| `attendre 500 ms` · `attendre 2 secondes` · `attendre 10 microsecondes` | `delay` / `delayMicroseconds` |
| `jouer note 440 sur broche 8 pendant 200 ms` · `arrêter le son sur broche 8` | `tone` / `noTone` |
| `port série à 115200 bauds` | `Serial.begin(115200)` (9600 par défaut) |
| `quand broche 2 passe à bas` ... `fin` | interruption (`attachInterrupt`, FALLING / RISING / CHANGE) |
| `toutes les 500 ms` ... `fin` | tâche périodique sans blocage (`millis`) |
| `répéter toujours` ... `fin` (à la fin du programme) | devient `loop()` |

Les broches peuvent être des nombres (`13`), des noms (`A0`, `PA5`, `PC13`), `la led` ou une variable entière (`broche rouge`).
Les variables modifiées dans une interruption sont automatiquement déclarées `volatile`.
`écrire` envoie le texte sur le port série.

## 14. Modules, bibliothèques, C++ direct
```
utiliser "outils"                       # importe outils.parle (à côté du programme, sinon bibliothèque standard)
utiliser "maths"                        # module de la bibliothèque standard
utiliser la bibliothèque "Servo.h"      # #include <Servo.h>

code C++ global                         # déclarations C++ au niveau du fichier
Servo moteur;
fin

code C++                                # C++ inséré tel quel (registres, bibliothèques...)
moteur.write(v_angle);                  # une variable PARLE « angle » s'appelle v_angle en C++
fin
```
Avec `code C++`, tu as accès à tout ce que permet le C++ : registres du microcontrôleur, bibliothèques Arduino et HAL STM32, etc.

## Mots réservés
`a` (c'est « à »), `de`, `et`, `ou`, `non`, `si`, `sinon`, `alors`, `fin`, `pour`, `dans`, `tant`, `que`, `fois`, `est`, `plus`, `moins`, `vrai`, `faux`, `liste`, `texte`, `entier`, `décimal`, `booléen`, `broche`, `haut`, `bas`, `en`, `par`, `sur`, `avec`, `pas`, `vaut`, `lire`, `le`, `la`, `les`, `un`, `une`…
Si tu en utilises un comme nom de variable, le compilateur te le dit.

## Portée des variables
- Les variables créées hors des fonctions sont **globales au fichier** (programme ou module).
- Les fonctions d'un fichier voient les variables globales de **ce fichier seulement**. Un module ne peut donc pas modifier par erreur les variables de ton programme.
- Les variables créées dans une fonction sont **locales** à cette fonction, de même que ses paramètres.
- Les fonctions et les types sont visibles partout après `utiliser`.

## Garanties du compilateur
- Toute variable a un type unique, connu à la compilation.
- Aucune conversion avec perte n'est implicite : décimal → entier et texte → nombre doivent être écrits.
- Une condition doit être un booléen.
- Le nombre et le type des arguments de chaque appel sont vérifiés.
- Les accès hors limites (listes, textes, clés de dictionnaire) sont détectés à l'exécution, avec le numéro de ligne.
- Une phrase que le compilateur ne reconnaît pas est une erreur : il ne devine jamais.

