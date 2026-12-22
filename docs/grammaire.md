# Grammaire formelle de PARLE 1.0

Ce document définit précisément ce que le compilateur accepte. Il utilise la notation EBNF :
`[x]` = facultatif, `{x}` = répété zéro fois ou plus, `x | y` = l'un ou l'autre, `"mot"` = mot littéral.

## 1. Lexique

**Normalisation.** Avant l'analyse, chaque mot est mis en minuscules et ses accents sont retirés (`Écrire` → `ecrire`).
Les deux-points `:` et les points-virgules `;` sont ignorés, ainsi qu'un point final.

**Mots ignorés** (articles) : `le la les un une`, ainsi que `l'` (élision).
**Mots remplacés** : `du des d'` → `de` · `au aux` → `a` · `qu'` → `que`.

```
mot        = lettre { lettre | chiffre | "_" } ;
nombre     = entier_lit | decimal_lit ;
entier_lit = chiffre { chiffre | "_" } | "0x" hex { hex } | "0b" ("0"|"1") { "0" | "1" } ;
decimal_lit= chiffre { chiffre } "." chiffre { chiffre } ;
texte_lit  = '"' { caractère | échappement | "{" expression "}" } '"' ;   (« » acceptés)
échappement= "\n" | "\t" | "\\" | '\"' | "\{" | "\}" ;
symbole    = "+" "-" "*" "/" "%" "^" "**" "=" "==" "!=" "<" ">" "<=" ">=" "(" ")" "[" "]" "," "." ;
commentaire= "#" … fin de ligne | "//" … fin de ligne | ligne commençant par "note :" ;
```
Une instruction occupe exactement **une ligne**. Les blocs se terminent par une ligne commençant par `fin`.

## 2. Programme
```
programme   = { instruction } ;
bloc        = { instruction } "fin" [ … ] ;
```

## 3. Instructions
```
instruction =
    affichage | calcul | affectation | declaration | constante | demande
  | modification | operation_liste
  | si | tant_que | repeter | pour | pour_chaque | toujours
  | "sortir" | "continuer" | "arreter" ["programme"]
  | fonction | type | retour | appel
  | essayer | "erreur" expression | verifier
  | module | code_cpp
  | materiel ;

affichage   = ("ecrire"|"afficher"|"montrer"|"dire") ":" texte_brut
            | ("ecrire"|…) ["sans retour"] expression { "," expression } ["sans retour"]
            | "ecrire" expression "dans" "fichier" expression
            | "ecrire" expression "sur" broche ;
texte_brut  = tout le reste de la ligne, avec { expression } pour insérer des valeurs ;
calcul      = "calculer" expression [ "dans" cible ] ;

affectation = cible ("=" | "vaut" | "devient" | "prend" "valeur") expression
            | "mettre" expression "dans" cible ;
declaration = nom "est" type [ ("valant" | "=") expression ] ;
constante   = "constante" nom ("=" | "vaut") expression ;
demande     = "demander" [type_simple] [texte_lit] ["dans"] cible ;
cible       = nom | expression_postfixe ;          (* variable, champ, élément de liste ou de dictionnaire *)

modification= "ajouter" expression "a" cible          (* nombre : +=, texte : concaténation, liste : ajout *)
            | "ajouter" expression "a" "fichier" expression
            | "retirer" ["cle"] expression ("de"|"a") cible
            | "retirer" "element" expression "de" cible
            | ("augmenter"|"diminuer") cible ["de" expression]
            | ("multiplier"|"diviser") cible "par" expression
            | cible ("augmente"|"diminue") "de" expression ;
operation_liste =
              "inserer" expression "a" "position" expression "dans" cible
            | "vider" cible | "inverser" cible
            | "trier" cible ["par" nom] ["dans" "ordre" "decroissant"] ;

si          = "si" condition "alors" instruction [ ligne "sinon" instruction ]      (* une ligne *)
            | "si" condition ["alors"] { instruction }
              { "sinon" "si" condition ["alors"] { instruction } }
              [ "sinon" { instruction } ] "fin" ;
tant_que    = "tant" "que" condition ["faire"] bloc ;
repeter     = "repeter" expression "fois" bloc ;
toujours    = ("repeter" "toujours" | "repeter" "a" "infini" | "boucle" "infinie" | "pour" "toujours") bloc ;
pour        = "pour" nom ["allant"] "de" expression "a" expression [["par"] "pas" "de" expression] bloc ;
pour_chaque = "pour" "chaque" nom ("dans"|"de") expression bloc ;

fonction    = "fonction" nom [ parametres ] [ ("renvoie"|"retourne"|"donne") type ] bloc ;
parametres  = ("prend"|"avec"|"recoit") param { ("," | "et") param }
            | "(" [ param { "," param } ] ")" ;
param       = nom ["en"|"de"|"comme"] type ;
retour      = ("retourner"|"renvoyer"|"rendre") [ expression ] ;
appel       = ["appeler"] expression_appel ;

type        = ("type"|"structure"|"classe") nom
              { nom ["est"|"a"] type [("valant"|"=") expression] | fonction }
              "fin" ;

essayer     = "essayer" { instruction } "sinon" { instruction } "fin" ;   (* PC uniquement *)
verifier    = "verifier" condition [ "sinon" expression ] ;
module      = ("utiliser"|"inclure"|"importer") ["bibliotheque"|"module"|"fichier"] texte_lit ;
code_cpp    = "code" "C++" ["global"] ⏎ { ligne C++ brute } ⏎ "fin" ;

materiel    = broche "en" ("sortie" | "entree" ["avec" "pullup"])
            | ("allumer"|"eteindre"|"basculer") broche
            | "attendre" expression unite
            | "jouer" ["note"|"son"|"frequence"] expression "sur" broche ["pendant" expression unite]
            | ("arreter"|"couper") "son" ["sur"] broche
            | "quand" broche ("passe" "a" ("bas"|"haut") | "change") bloc
            | "toutes" expression unite bloc
            | "port" "serie" "a" expression "bauds" ;
broche      = ["broche"|"pin"] (entier_lit | mot) | "led" ;
unite       = "ms" | "millisecondes" | "secondes" | "s" | "minutes" | "heures" | "microsecondes" | "us" ;
```

## 4. Types
```
type        = type_simple | "liste" ["de"] type
            | "dictionnaire" ["de"] ("entier"|"texte") "vers" type
            | nom_de_type ;
type_simple = "entier" | "decimal" | "texte" | "booleen" ;   (pluriels acceptés : entiers, décimaux…)
```

## 5. Expressions (de la priorité la plus faible à la plus forte)
```
expression  = ou ;
ou          = et { ("ou" | "||") et } ;
et          = non { ("et" | "&&") non } ;
non         = ("non" | "!") non | comparaison ;
comparaison = addition [ comparateur ] ;
comparateur = ("="|"=="|"!="|"<"|">"|"<="|">=") addition
            | ["n'"] "est" ["pas"] ( "egal" "a" | "different" "de"
                                   | ("superieur"|"plus grand") ["ou" "egal"] ("a"|"que")
                                   | ("inferieur"|"plus petit") ["ou" "egal"] ("a"|"que") ) addition
            | "est" ("pair" | "impair" | "vide" | "vrai" | "faux")
            | "est" "entre" addition "et" addition
            | "est" ("multiple" "de" | "divisible" "par") addition
            | "est" addition                       (* égalité *)
            | "vaut" addition
            | ["ne"] "contient" ["pas"] addition ;
addition    = multiplication { ("plus"|"+"|"moins"|"-") multiplication } ;
multiplication = puissance { ("fois"|"*"|"multiplie" "par"|"divise" "par"|"/"
                             |"divise" "entierement" "par"|"modulo"|"%") puissance } ;
puissance   = unaire [ ("puissance"|"^"|"**") puissance ] ;
unaire      = ("-"|"moins") unaire | postfixe ;
postfixe    = primaire { "." nom [arguments] | "[" expression "]" | "en" type_simple } ;
argument    = ["-"|"moins"] primaire { "." nom [arguments] | "[" expression "]" } ;

primaire    = nombre | texte_lit | "vrai" | "faux" | "pi" | "haut" | "bas"
            | "(" expression ")" | "[" expression { "," expression } "]"
            | "liste" ("de" addition { "," addition } | "vide" "de" type | "(" … ")")
            | "dictionnaire" ("de" addition "vers" addition { "," addition "vers" addition } | "vide" "de" type "vers" type)
            | ("nouveau"|"nouvelle") nom_de_type ["avec" nom "=" addition { "," nom "=" addition }]
            | nom_de_type "(" [expression { "," expression }] ")"
            | "au" "hasard" "entre" addition "et" addition
            | ("plus grand"|"plus petit") "entre" addition "et" addition
            | "temps" "ecoule"
            | "lire" (broche | "fichier" argument | "ligne")
            | "fichier" argument "existe"
            | fonction_integree "de" argument
            | ("element"|"caractere") argument "de" argument
            | "morceau" "de" argument "de" argument "a" argument
            | "position" "de" argument "dans" argument
            | "decouper" argument "par" argument
            | "joindre" argument "avec" argument
            | "remplacer" argument "par" argument "dans" argument
            | ("cles"|"valeurs") "de" argument
            | "message" "de" "erreur" | "ligne" "de" "erreur"
            | nom_de_champ "de" argument [arguments]   (* champ ou méthode d'un objet *)
            | nom_de_fonction [arguments]
            | nom ;                                    (* variable *)
arguments   = "(" [expression { "," expression }] ")" | "avec" addition { "," addition } | "de" argument ;

fonction_integree = "racine" ["carree"] | "carre" | "cube" | "valeur absolue" | "arrondi" | "partie entiere"
            | "factorielle" | "sinus" | "cosinus" | "tangente" | "arcsinus" | "arccosinus" | "arctangente"
            | "logarithme" | "exponentielle" | "majuscules" | "minuscules" | "nettoyer"
            | "taille" | "longueur" | "somme" | "moyenne" | "minimum" | "maximum"
            | "premier" ["element"] | "dernier" ["element"] | "texte" | "lignes" ;
```

## 6. Règles de typage
| Expression | Types acceptés | Résultat |
|---|---|---|
| `a plus b` | nombres | entier si les deux sont entiers, sinon décimal |
| `a plus b` | l'un est un texte | texte (l'autre est converti) |
| `a plus b` | deux listes du même type | liste |
| `a moins/fois b` | nombres | entier ou décimal |
| `a divisé par b` | nombres | **décimal** |
| `a divisé entièrement par b`, `a modulo b` | entiers | entier |
| `a puissance b` | nombres | entier si les deux sont entiers, sinon décimal |
| comparaisons `< > <= >=` | deux nombres ou deux textes | booléen |
| `=`, `!=` | même type (ou deux nombres) | booléen |
| `et`, `ou`, `non` | booléens | booléen |
| condition de `si`, `tant que`, `vérifier` | booléen uniquement | |

**Conversions implicites autorisées** (sans perte) : entier → décimal, liste d'entiers → liste de décimaux.
Toutes les autres conversions doivent être écrites : `en entier`, `en décimal`, `en texte`, `arrondi de`, `partie entière de`.

## 7. Résolution des noms
1. Variables locales et paramètres de la fonction en cours.
2. Champs de l'objet en cours (dans une méthode).
3. Variables globales **du même fichier**.
4. Fonctions et types (visibles dans tout le programme et les modules utilisés).

Les noms ne tiennent pas compte de la casse ni des accents : `Âge` et `age` désignent la même variable.
Les mots réservés ne peuvent pas servir de noms.
