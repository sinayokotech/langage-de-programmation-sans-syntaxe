"""PARLE en anglais.

Un fichier qui commence par « language english » s'écrit avec des mots anglais.
Chaque tournure anglaise est ramenée, mot à mot et de façon déterministe, à la
forme française canonique que le compilateur analyse. Le typage, les
vérifications et le code produit sont donc exactement les mêmes dans les deux
langues : seule la surface change.

La table est volontairement faite de tournures de plusieurs mots (« sum of »,
« is greater than »...) plutôt que de mots isolés, pour que les noms de
variables courants (sum, count, value...) restent libres.
"""
import re

# Ligne qui active l'anglais (1re instruction du fichier).
RE_LANGUE = re.compile(r"(?i)^\s*(?:language|langue)\s*:?\s*(english|anglais|anglaise)\s*$")
RE_LANGUE_FR = re.compile(r"(?i)^\s*(?:language|langue)\s*:?\s*(french|francais|français|française|francaise)\s*$")

ARTICLES = {"the", "a", "an"}

# Verbes d'affichage reconnus en début de ligne pour « print: texte brut ».
AFFICHER = ("print", "display", "show", "say")

# (tournure anglaise) -> (forme française canonique, sans accents ni articles)
# Les articles anglais (the, a, an) sont retirés AVANT la recherche.
_TABLE = {
    # --- affichage, saisie
    "print": "ecrire", "display": "ecrire", "show": "ecrire", "say": "ecrire", "write": "ecrire",
    "print without newline": "ecrire sans retour", "without newline": "sans retour",
    "calculate": "calculer", "compute": "calculer",
    "ask": "demander", "ask for": "demander",
    "read line": "lire ligne", "read": "lire",
    # --- types
    "integer": "entier", "integers": "entier", "int": "entier",
    "decimal": "decimal", "decimals": "decimal", "float": "decimal", "floats": "decimal",
    "real": "decimal", "reals": "decimal",
    "text": "texte", "texts": "texte", "string": "texte", "strings": "texte",
    "boolean": "booleen", "booleans": "booleen", "bool": "booleen",
    "list of": "liste de", "lists of": "liste de", "empty list of": "liste vide de",
    "empty list": "liste vide", "empty": "vide",
    "dictionary of": "dictionnaire de", "empty dictionary of": "dictionnaire vide de",
    "dictionary": "dictionnaire", "empty dictionary": "dictionnaire vide",
    "type": "type", "new": "nouveau", "with": "avec",
    "true": "vrai", "false": "faux", "yes": "vrai", "no": "faux",
    # --- variables
    "is": "est", "becomes": "devient", "with value": "valant", "worth": "valant",
    "constant": "constante", "put": "mettre", "set": "mettre", "into": "dans", "in": "dans",
    "add": "ajouter", "append": "ajouter", "remove": "retirer", "insert": "inserer",
    "increase": "augmenter", "decrease": "diminuer", "increment": "augmenter", "decrement": "diminuer",
    "increases by": "augmente de", "decreases by": "diminue de",
    "multiply": "multiplier", "divide": "diviser",
    "to": "a", "from": "de", "of": "de", "by": "par", "at": "a", "on": "sur", "as": "en",
    # --- calculs
    "plus": "plus", "minus": "moins", "times": "fois", "multiplied by": "fois",
    "divided by": "divise par", "div": "divise entierement par", "divided exactly by": "divise entierement par",
    "modulo": "modulo", "mod": "modulo", "to power of": "puissance", "power": "puissance",
    "square root of": "racine de", "root of": "racine de", "square of": "carre de", "cube of": "cube de",
    "absolute value of": "valeur absolue de", "round of": "arrondi de", "rounded": "arrondi de",
    "integer part of": "partie entiere de", "factorial of": "factorielle de",
    "sine of": "sinus de", "cosine of": "cosinus de", "tangent of": "tangente de",
    "logarithm of": "logarithme de", "log of": "logarithme de", "exponential of": "exponentielle de",
    "random between": "a hasard entre", "at random between": "a hasard entre",
    "greatest between": "plus grand entre", "smallest between": "plus petit entre",
    "elapsed time": "temps ecoule",
    "between": "entre", "and": "et", "or": "ou", "not": "non",
    # --- conditions
    "if": "si", "then": "alors", "else": "sinon", "otherwise": "sinon", "else if": "sinon si", "end": "fin",
    "is equal to": "est egal a", "equals": "est egal a", "is not equal to": "est pas egal a",
    "is different from": "est different de", "is not": "est pas", "isn t": "est pas",
    "is greater than": "est superieur a", "is more than": "est superieur a", "is bigger than": "est superieur a",
    "is less than": "est inferieur a", "is smaller than": "est inferieur a",
    "is greater than or equal to": "est superieur ou egal a", "is at least": "est superieur ou egal a",
    "is less than or equal to": "est inferieur ou egal a", "is at most": "est inferieur ou egal a",
    "is even": "est pair", "is odd": "est impair", "is empty": "est vide",
    "is multiple of": "est multiple de", "is divisible by": "est divisible par",
    "contains": "contient", "does not contain": "ne contient pas", "doesn t contain": "ne contient pas",
    # --- boucles
    "repeat": "repeter", "forever": "toujours", "always": "toujours",
    "for": "pour", "for each": "pour chaque", "each": "chaque", "step": "pas de",
    "while": "tant que", "break": "sortir", "continue": "continuer",
    # --- fonctions
    "function": "fonction", "takes": "prend", "returns": "renvoie", "return": "retourner",
    "call": "appeler",
    # --- listes, textes, dictionnaires
    "element": "element", "item": "element", "elements": "element", "items": "element",
    "position": "position", "clear": "vider", "sort": "trier", "reverse": "inverser",
    "descending order": "ordre decroissant", "ascending order": "ordre croissant",
    "length of": "taille de", "size of": "taille de", "sum of": "somme de",
    "average of": "moyenne de", "mean of": "moyenne de",
    "minimum of": "minimum de", "maximum of": "maximum de",
    "first element of": "premier element de", "last element of": "dernier element de",
    "first item of": "premier element de", "last item of": "dernier element de",
    "position of": "position de",
    "uppercase of": "majuscules de", "lowercase of": "minuscules de",
    "character": "caractere", "substring of": "morceau de", "slice of": "morceau de",
    "split": "decouper", "join": "joindre", "replace": "remplacer", "lines of": "lignes de",
    "trim of": "nettoyer de", "trim": "nettoyer",
    "key": "cle", "keys of": "cles de", "values of": "valeurs de",
    # --- fichiers, erreurs
    "file": "fichier", "exists": "existe",
    "check": "verifier", "error": "erreur", "stop program": "arreter programme",
    "try": "essayer", "catch": "sinon", "except": "sinon",
    "error message": "message de erreur", "error line": "ligne de erreur",
    # --- électronique
    "pin": "broche", "output": "sortie", "input": "entree", "pullup": "pullup",
    "turn on": "allumer", "switch on": "allumer", "turn off": "eteindre", "switch off": "eteindre",
    "toggle": "basculer", "high": "haut", "low": "bas",
    "wait": "attendre", "pause": "attendre",
    "millisecond": "ms", "milliseconds": "ms", "second": "seconde", "seconds": "secondes",
    "minute": "minute", "minutes": "minutes", "hour": "heure", "hours": "heures",
    "microsecond": "microseconde", "microseconds": "microsecondes",
    "play note": "jouer note", "stop sound": "arreter son",
    "serial port": "port serie", "baud": "bauds",
    "when": "quand", "goes": "passe a", "changes": "change",
    "every": "toutes",
    # --- modules
    "use": "utiliser", "use library": "utiliser bibliotheque", "library": "bibliotheque",
}

TABLE = {tuple(k.split()): tuple(v.split()) for k, v in _TABLE.items()}
LONGUEUR_MAX = max(len(k) for k in TABLE)

# Mots anglais qui, en tête d'une ligne d'un fichier français, trahissent un
# programme écrit en anglais sans la ligne « language english ».
MOTS_INDICES = {"print", "if", "while", "for", "function", "end", "repeat", "return", "display", "ask", "wait"}


def traduire(toks, Tok):
    """Remplace les tournures anglaises par la forme canonique. Les textes, les
    nombres et les symboles ne sont jamais touchés ; une tournure ne déborde
    jamais d'une suite de mots consécutifs."""
    out, i = [], 0
    while i < len(toks):
        t = toks[i]
        if t.k != "mot":
            out.append(t)
            i += 1
            continue
        trouve = None
        for n in range(min(LONGUEUR_MAX, len(toks) - i), 0, -1):
            seg = toks[i:i + n]
            if all(x.k == "mot" for x in seg):
                cle = tuple(x.v for x in seg)
                if cle in TABLE:
                    trouve = (n, TABLE[cle])
                    break
        if trouve:
            n, fr = trouve
            src = toks[i:i + n]
            raw = " ".join(x.raw for x in src)
            for j, w in enumerate(fr):               # chaque mot garde la position de son mot anglais
                out.append(Tok("mot", w, src[min(j, n - 1)].pos, raw))
            i += n
        else:
            out.append(t)
            i += 1
    return ajuster(out)


def ajuster(T):
    """Quelques prépositions anglaises dépendent du verbe : on les règle ici."""
    mots = [t.v if t.k == "mot" else None for t in T]
    tete = mots[0] if mots else None

    def changer(ancien, nouveau, sauf_debut=0):
        for j in range(sauf_debut, len(T)):
            if T[j].k == "mot" and T[j].v == ancien:
                T[j].v = nouveau

    if tete in ("augmenter", "diminuer"):          # increase x by 5 -> augmenter x de 5
        changer("par", "de")
    if "remplacer" in mots:                          # t2 = replace "a" with "b" in t
        changer("avec", "par", mots.index("remplacer"))
    if "jouer" in mots:                              # play note 440 on pin 8 for 200 ms
        changer("pour", "pendant", mots.index("jouer"))
    if tete == "ecrire" and "fichier" in mots:      # write "x" to file "f.txt"
        changer("a", "dans")
    if "dictionnaire" in mots:                       # dictionary of "Ada" to 36
        for j, t in enumerate(T):
            if t.k == "mot" and t.v == "a" and t.raw.lower() == "to":
                t.v = "vers"
    return T
