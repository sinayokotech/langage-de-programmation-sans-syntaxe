# PARLE in English

PARLE programs can be written in English. Put `language english` on the first line:

```
language english
function is_prime takes n integer returns boolean
    if n is less than 2 then return false
    for d from 2 to n
        if d times d is greater than n then break
        if n is a multiple of d then return false
    end
    return true
end

primes = empty list of integers
for n from 1 to 50
    if is_prime(n) then add n to primes
end
print: Prime numbers: {primes}
```

```
language english
set the led as output
repeat forever
    turn on the led
    wait 500 ms
    turn off the led
    wait 500 ms
end
```

## How it works

Each English phrase is mapped, word for word and deterministically, to PARLE's
canonical form. Typing, checks and the generated code are **exactly the same**
in both languages: the test suite compiles English and French versions of the
same programs and checks that the C++ output is identical.

- Articles (`the`, `a`, `an`) are ignored.
- A file is written in one language. Modules can be in either language.
- Booleans print as `true` / `false` in an English program.
- Compiler messages are in French for now.

## Vocabulary

This table is generated from the compiler itself (`parle/anglais.py`).

| English | PARLE (canonical form) |
|---|---|
| `absolute value of` | `valeur absolue de` |
| `add` | `ajouter` |
| `always` | `toujours` |
| `and` | `et` |
| `append` | `ajouter` |
| `as` | `en` |
| `ascending order` | `ordre croissant` |
| `ask` | `demander` |
| `ask for` | `demander` |
| `at` | `a` |
| `at random between` | `a hasard entre` |
| `average of` | `moyenne de` |
| `baud` | `bauds` |
| `becomes` | `devient` |
| `between` | `entre` |
| `bool` | `booleen` |
| `boolean` | `booleen` |
| `booleans` | `booleen` |
| `break` | `sortir` |
| `by` | `par` |
| `calculate` | `calculer` |
| `call` | `appeler` |
| `catch` | `sinon` |
| `changes` | `change` |
| `character` | `caractere` |
| `check` | `verifier` |
| `clear` | `vider` |
| `compute` | `calculer` |
| `constant` | `constante` |
| `contains` | `contient` |
| `continue` | `continuer` |
| `cosine of` | `cosinus de` |
| `cube of` | `cube de` |
| `decimal` | `decimal` |
| `decimals` | `decimal` |
| `decrease` | `diminuer` |
| `decreases by` | `diminue de` |
| `decrement` | `diminuer` |
| `descending order` | `ordre decroissant` |
| `dictionary` | `dictionnaire` |
| `dictionary of` | `dictionnaire de` |
| `display` | `ecrire` |
| `div` | `divise entierement par` |
| `divide` | `diviser` |
| `divided by` | `divise par` |
| `divided exactly by` | `divise entierement par` |
| `does not contain` | `ne contient pas` |
| `doesn t contain` | `ne contient pas` |
| `each` | `chaque` |
| `elapsed time` | `temps ecoule` |
| `element` | `element` |
| `elements` | `element` |
| `else` | `sinon` |
| `else if` | `sinon si` |
| `empty` | `vide` |
| `empty dictionary` | `dictionnaire vide` |
| `empty dictionary of` | `dictionnaire vide de` |
| `empty list` | `liste vide` |
| `empty list of` | `liste vide de` |
| `end` | `fin` |
| `equals` | `est egal a` |
| `error` | `erreur` |
| `error line` | `ligne de erreur` |
| `error message` | `message de erreur` |
| `every` | `toutes` |
| `except` | `sinon` |
| `exists` | `existe` |
| `exponential of` | `exponentielle de` |
| `factorial of` | `factorielle de` |
| `false` | `faux` |
| `file` | `fichier` |
| `first element of` | `premier element de` |
| `first item of` | `premier element de` |
| `float` | `decimal` |
| `floats` | `decimal` |
| `for` | `pour` |
| `for each` | `pour chaque` |
| `forever` | `toujours` |
| `from` | `de` |
| `function` | `fonction` |
| `goes` | `passe a` |
| `greatest between` | `plus grand entre` |
| `high` | `haut` |
| `hour` | `heure` |
| `hours` | `heures` |
| `if` | `si` |
| `in` | `dans` |
| `increase` | `augmenter` |
| `increases by` | `augmente de` |
| `increment` | `augmenter` |
| `input` | `entree` |
| `insert` | `inserer` |
| `int` | `entier` |
| `integer` | `entier` |
| `integer part of` | `partie entiere de` |
| `integers` | `entier` |
| `into` | `dans` |
| `is` | `est` |
| `is at least` | `est superieur ou egal a` |
| `is at most` | `est inferieur ou egal a` |
| `is bigger than` | `est superieur a` |
| `is different from` | `est different de` |
| `is divisible by` | `est divisible par` |
| `is empty` | `est vide` |
| `is equal to` | `est egal a` |
| `is even` | `est pair` |
| `is greater than` | `est superieur a` |
| `is greater than or equal to` | `est superieur ou egal a` |
| `is less than` | `est inferieur a` |
| `is less than or equal to` | `est inferieur ou egal a` |
| `is more than` | `est superieur a` |
| `is multiple of` | `est multiple de` |
| `is not` | `est pas` |
| `is not equal to` | `est pas egal a` |
| `is odd` | `est impair` |
| `is smaller than` | `est inferieur a` |
| `isn t` | `est pas` |
| `item` | `element` |
| `items` | `element` |
| `join` | `joindre` |
| `key` | `cle` |
| `keys of` | `cles de` |
| `last element of` | `dernier element de` |
| `last item of` | `dernier element de` |
| `length of` | `taille de` |
| `library` | `bibliotheque` |
| `lines of` | `lignes de` |
| `list of` | `liste de` |
| `lists of` | `liste de` |
| `log of` | `logarithme de` |
| `logarithm of` | `logarithme de` |
| `low` | `bas` |
| `lowercase of` | `minuscules de` |
| `maximum of` | `maximum de` |
| `mean of` | `moyenne de` |
| `microsecond` | `microseconde` |
| `microseconds` | `microsecondes` |
| `millisecond` | `ms` |
| `milliseconds` | `ms` |
| `minimum of` | `minimum de` |
| `minus` | `moins` |
| `minute` | `minute` |
| `minutes` | `minutes` |
| `mod` | `modulo` |
| `modulo` | `modulo` |
| `multiplied by` | `fois` |
| `multiply` | `multiplier` |
| `new` | `nouveau` |
| `no` | `faux` |
| `not` | `non` |
| `of` | `de` |
| `on` | `sur` |
| `or` | `ou` |
| `otherwise` | `sinon` |
| `output` | `sortie` |
| `pause` | `attendre` |
| `pin` | `broche` |
| `play note` | `jouer note` |
| `plus` | `plus` |
| `position` | `position` |
| `position of` | `position de` |
| `power` | `puissance` |
| `print` | `ecrire` |
| `print without newline` | `ecrire sans retour` |
| `pullup` | `pullup` |
| `put` | `mettre` |
| `random between` | `a hasard entre` |
| `read` | `lire` |
| `read line` | `lire ligne` |
| `real` | `decimal` |
| `reals` | `decimal` |
| `remove` | `retirer` |
| `repeat` | `repeter` |
| `replace` | `remplacer` |
| `return` | `retourner` |
| `returns` | `renvoie` |
| `reverse` | `inverser` |
| `root of` | `racine de` |
| `round of` | `arrondi de` |
| `rounded` | `arrondi de` |
| `say` | `ecrire` |
| `second` | `seconde` |
| `seconds` | `secondes` |
| `serial port` | `port serie` |
| `set` | `mettre` |
| `show` | `ecrire` |
| `sine of` | `sinus de` |
| `size of` | `taille de` |
| `slice of` | `morceau de` |
| `smallest between` | `plus petit entre` |
| `sort` | `trier` |
| `split` | `decouper` |
| `square of` | `carre de` |
| `square root of` | `racine de` |
| `step` | `pas de` |
| `stop program` | `arreter programme` |
| `stop sound` | `arreter son` |
| `string` | `texte` |
| `strings` | `texte` |
| `substring of` | `morceau de` |
| `sum of` | `somme de` |
| `switch off` | `eteindre` |
| `switch on` | `allumer` |
| `takes` | `prend` |
| `tangent of` | `tangente de` |
| `text` | `texte` |
| `texts` | `texte` |
| `then` | `alors` |
| `times` | `fois` |
| `to` | `a` |
| `to power of` | `puissance` |
| `toggle` | `basculer` |
| `trim` | `nettoyer` |
| `trim of` | `nettoyer de` |
| `true` | `vrai` |
| `try` | `essayer` |
| `turn off` | `eteindre` |
| `turn on` | `allumer` |
| `type` | `type` |
| `uppercase of` | `majuscules de` |
| `use` | `utiliser` |
| `use library` | `utiliser bibliotheque` |
| `values of` | `valeurs de` |
| `wait` | `attendre` |
| `when` | `quand` |
| `while` | `tant que` |
| `with` | `avec` |
| `with value` | `valant` |
| `without newline` | `sans retour` |
| `worth` | `valant` |
| `write` | `ecrire` |
| `yes` | `vrai` |
