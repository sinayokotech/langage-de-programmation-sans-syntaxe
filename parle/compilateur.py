#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PARLE 2 — un vrai langage de programmation en français.

Chaîne de compilation :
    fichier .parle ──> analyse des phrases ──> vérification des types
                   ──> C++ portable ──> g++ (PC)  |  Arduino / ESP32 / STM32 (carte)

Le compilateur est déterministe : la même phrase donne toujours le même programme.
Si une phrase est ambiguë ou imprécise, la compilation s'arrête avec une erreur claire.
"""
import argparse
import difflib
import os
import re
import shutil
import subprocess
import sys
import tempfile

try:
    from . import anglais
except ImportError:          # lancé comme simple script
    import anglais

VERSION = "1.0.0"
ICI = os.path.dirname(os.path.abspath(__file__))

# ============================================================================
#  Outils
# ============================================================================
_ACC = str.maketrans(
    "àâäáãéèêëíìîïóòôöõúùûüçñœÀÂÄÁÃÉÈÊËÍÌÎÏÓÒÔÖÕÚÙÛÜÇÑ’",
    "aaaaaeeeeiiiiooooouuuucnoAAAAAEEEEIIIIOOOOOUUUUCN'")


def sans_accents(s):
    return s.translate(_ACC)


class ErreurParle(Exception):
    def __init__(self, num, msg, texte="", fichier=""):
        super().__init__(msg)
        self.num, self.msg, self.texte, self.fichier = num, msg, texte, fichier

    def __str__(self):
        s = f"{self.fichier}:{self.num}: erreur : {self.msg}"
        if self.texte:
            s += f"\n   {self.num:>4} | {self.texte}"
        return s


class Ligne:
    def __init__(self, num, texte, toks, fichier, cpp=None, langue="fr"):
        self.num, self.texte, self.toks, self.fichier, self.cpp = num, texte, toks, fichier, cpp
        self.langue = langue

    def err(self, msg):
        raise ErreurParle(self.num, msg, self.texte, self.fichier)


class Tok:
    __slots__ = ("k", "v", "pos", "raw")

    def __init__(self, k, v, pos, raw):
        self.k, self.v, self.pos, self.raw = k, v, pos, raw

    def __repr__(self):
        return f"{self.k}:{self.v}"


MOTS_VIDES = {"le", "la", "les", "l", "un", "une"}
ALIAS = {"du": "de", "des": "de", "d": "de", "au": "a", "aux": "a", "qu": "que"}
TOK_RE = re.compile(r"""
 (?P<esp>\s+)
|(?P<txt>"(?:[^"\\]|\\.)*")
|(?P<nb>0[xX][0-9a-fA-F_]+|0[bB][01_]+|\d[\d_]*(?:\.\d+)?)
|(?P<mot>[^\W\d]\w*)
|(?P<apo>['’])
|(?P<sym>==|!=|<=|>=|\*\*|&&|\|\||[-+*/%^=<>()\[\],.:!;])
""", re.X)


def tokeniser(texte, num, fichier, langue="fr"):
    if langue == "en":
        return tokeniser_anglais(texte, num, fichier)
    toks, i = [], 0
    while i < len(texte):
        m = TOK_RE.match(texte, i)
        if not m:
            raise ErreurParle(num, f"caractère inattendu « {texte[i]} »", texte, fichier)
        k, s = m.lastgroup, m.group()
        if k == "mot":
            v = sans_accents(s).lower()
            elision = m.end() < len(texte) and texte[m.end()] in "'’"
            if v in ("l", "d", "qu", "j", "s", "c", "m", "t") and not elision:
                pass                                   # simple nom de variable
            else:
                v = ALIAS.get(v, v)
            if v not in MOTS_VIDES or (v == "l" and not elision):
                toks.append(Tok("mot", v, i, s))
        elif k == "nb":
            toks.append(Tok("nb", s.replace("_", ""), i, s))
        elif k == "txt":
            toks.append(Tok("txt", s[1:-1], i, s))
        elif k == "sym" and s not in (":", ";"):
            toks.append(Tok("sym", s, i, s))
        i = m.end()
    while toks and toks[-1].k == "sym" and toks[-1].v == ".":
        toks.pop()
    return toks


def tokeniser_anglais(texte, num, fichier):
    toks, i = [], 0
    while i < len(texte):
        m = TOK_RE.match(texte, i)
        if not m:
            raise ErreurParle(num, f"caractère inattendu « {texte[i]} »", texte, fichier)
        k, s = m.lastgroup, m.group()
        if k == "mot":
            v = sans_accents(s).lower()
            if v not in anglais.ARTICLES:
                toks.append(Tok("mot", v, i, s))
        elif k == "nb":
            toks.append(Tok("nb", s.replace("_", ""), i, s))
        elif k == "txt":
            toks.append(Tok("txt", s[1:-1], i, s))
        elif k == "sym" and s not in (":", ";"):
            toks.append(Tok("sym", s, i, s))
        i = m.end()
    while toks and toks[-1].k == "sym" and toks[-1].v == ".":
        toks.pop()
    return anglais.traduire(toks, Tok)


def langue_du_fichier(brutes):
    """« language english » sur la 1re instruction du fichier active l'anglais."""
    for b in brutes:
        s = couper_commentaire(b).strip()
        if not s:
            continue
        return "en" if anglais.RE_LANGUE.match(s) else "fr"
    return "fr"


def couper_commentaire(ligne):
    dans = False
    for i, c in enumerate(ligne):
        if c == '"' and (i == 0 or ligne[i - 1] != "\\"):
            dans = not dans
        elif not dans and (c == "#" or ligne.startswith("//", i)):
            return ligne[:i]
    return ligne


def mot(T, i):
    if i < 0:
        i += len(T)
    return T[i].v if 0 <= i < len(T) and T[i].k == "mot" else None


def trouver(T, mots, debut=0, dernier=False):
    """Indice d'un mot clé hors parenthèses/crochets."""
    prof, res = 0, None
    for i in range(debut, len(T)):
        t = T[i]
        if t.k == "sym" and t.v in "([":
            prof += 1
        elif t.k == "sym" and t.v in ")]":
            prof -= 1
        elif prof == 0 and t.k == "mot" and t.v in mots:
            if not dernier:
                return i
            res = i
    return res


def trouver_sym(T, syms, debut=0):
    prof = 0
    for i in range(debut, len(T)):
        t = T[i]
        if t.k == "sym" and t.v in "([":
            prof += 1
        elif t.k == "sym" and t.v in ")]":
            prof -= 1
        elif prof == 0 and t.k == "sym" and t.v in syms:
            return i
    return None


def decouper_virgules(T):
    parts, cur, prof = [], [], 0
    for t in T:
        if t.k == "sym" and t.v in "([":
            prof += 1
        elif t.k == "sym" and t.v in ")]":
            prof -= 1
        if prof == 0 and t.k == "sym" and t.v == ",":
            parts.append(cur)
            cur = []
        else:
            cur.append(t)
    parts.append(cur)
    return parts


def decoder_echappements(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            n = s[i + 1]
            out.append({"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "{": "\x01", "}": "\x02", "0": "\0"}.get(n, "\\" + n))
            i += 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def chaine_cpp(s):
    out = ['"']
    for ch in s.replace("\x01", "{").replace("\x02", "}"):
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\r":
            out.append("\\r")
        elif o < 32:
            out.append("\\%03o" % o)
        elif ch == "?":
            out.append("\\?")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


class N:
    """Noeud de l'arbre syntaxique."""

    def __init__(self, k, L, **kw):
        self.k, self.L = k, L
        self.__dict__.update(kw)


# ============================================================================
#  Analyse de la structure (blocs, instructions)
# ============================================================================
TYPES_BASE = {"entier": "entier", "entiers": "entier", "decimal": "decimal", "decimaux": "decimal",
              "reel": "decimal", "reels": "decimal", "texte": "texte", "textes": "texte",
              "booleen": "booleen", "booleens": "booleen"}
UNITES = {"ms": 1, "milliseconde": 1, "millisecondes": 1, "s": 1000, "sec": 1000, "seconde": 1000,
          "secondes": 1000, "minute": 60000, "minutes": 60000, "min": 60000, "heure": 3600000,
          "heures": 3600000, "us": 0.001, "microseconde": 0.001, "microsecondes": 0.001}


class Analyseur:
    def __init__(self, source, fichier, deja=None):
        self.fichier = fichier
        self.deja = deja if deja is not None else set()
        self.deja.add(os.path.abspath(fichier))
        self.lignes = []
        brutes = source.splitlines()
        self.langue = langue = langue_du_fichier(brutes)
        en = langue == "en"
        verbes = "ecrire|afficher|montrer|dire" + ("|" + "|".join(anglais.AFFICHER) if en else "")
        apres = "alors|sinon" + ("|then|else|otherwise" if en else "")
        i = 0
        while i < len(brutes):
            num, s = i + 1, brutes[i].strip()
            if anglais.RE_LANGUE.match(s) or anglais.RE_LANGUE_FR.match(s):
                i += 1
                continue
            m = re.match(r"(?i)^code\s+(?:c\+\+|cpp|c)\s*(global)?\s*:?\s*$", sans_accents(s))
            if m:
                bloc = []
                i += 1
                while i < len(brutes) and not re.match(r"(?i)^(fin|end)(\s+(du\s+)?code)?\s*$", brutes[i].strip()):
                    bloc.append(brutes[i])
                    i += 1
                if i >= len(brutes):
                    raise ErreurParle(num, "le bloc « code C++ » n'a pas de « fin »", s, fichier)
                self.lignes.append(Ligne(num, s, [], fichier, cpp=(bloc, bool(m.group(1)))))
                i += 1
                continue
            s = re.sub(r"«\s*", '"', re.sub(r"\s*»", '"', s)).replace("“", '"').replace("”", '"')
            s = couper_commentaire(s).strip()
            i += 1
            if not s or re.match(r"(?i)^(note|remarque)\s*:", sans_accents(s)):
                continue
            m = re.match(rf"(?i)^({verbes})\s*:", sans_accents(s)) or \
                re.search(rf"(?i)\b(?:{apres})\s+({verbes})\s*:", sans_accents(s))
            toks = tokeniser(s[:m.end(1)], num, fichier, langue) if m else tokeniser(s, num, fichier, langue)
            if not en and toks and toks[0].k == "mot" and toks[0].v in anglais.MOTS_INDICES and \
                    not (len(toks) > 1 and toks[1].k == "sym" and toks[1].v in ("=", "(", "[", ".")):
                raise ErreurParle(num, f"« {toks[0].raw} » est un mot anglais : pour écrire ce fichier en anglais, "
                                       "mets « language english » sur la 1re ligne", s, fichier)
            self.lignes.append(Ligne(num, s, toks, fichier, langue=langue))
        self.i = 0

    # ---- blocs
    def programme(self):
        corps, _ = self.bloc(racine=True)
        return corps

    def bloc(self, racine=False):
        corps = []
        while self.i < len(self.lignes):
            L = self.lignes[self.i]
            if mot(L.toks, 0) in ("fin", "sinon"):
                if racine:
                    L.err(f"« {L.toks[0].raw} » sans bloc ouvert (si, tant que, pour, fonction...)")
                return corps, L
            self.i += 1
            r = self.instruction(L)
            if isinstance(r, list):
                corps.extend(r)
            else:
                corps.append(r)
        return corps, None

    def jusqu_a_fin(self, L, quoi):
        corps, fin = self.bloc()
        if fin is None or mot(fin.toks, 0) != "fin":
            if fin is not None:
                fin.err(f"« sinon » inattendu dans le bloc « {quoi} » (ligne {L.num})")
            L.err(f"le bloc « {quoi} » commencé ici n'a pas de « fin »")
        self.i += 1
        return corps

    def sous_ligne(self, L, pos):
        texte = L.texte[pos:].strip()
        verbes = "ecrire|afficher|montrer|dire" + ("|" + "|".join(anglais.AFFICHER) if L.langue == "en" else "")
        m = re.match(rf"(?i)^({verbes})\s*:", sans_accents(texte))
        toks = tokeniser(m.group(1) if m else texte, L.num, L.fichier, L.langue)
        return Ligne(L.num, texte, toks, L.fichier, langue=L.langue)

    def broche(self, T, L):
        if T and mot(T, 0) in ("broche", "pin"):
            T = T[1:]
        if len(T) == 1 and (T[0].k in ("nb", "mot")):
            return T[0]
        if len(T) == 0:
            L.err("il manque le numéro de broche (ex : broche 13, broche A0, broche PA5, la led)")
        L.err("une broche s'écrit avec un seul mot : broche 13, broche A0, broche PA5 ou la led")

    def duree(self, T, L, quoi="attendre"):
        if not T or mot(T, -1) not in UNITES:
            L.err(f"précise l'unité de temps : « {quoi} 500 ms », « {quoi} 2 secondes »... "
                  "(ms, secondes, minutes, heures, microsecondes)")
        return T[:-1], UNITES[T[-1].v]

    # ---- une instruction
    def instruction(self, L):
        if L.cpp is not None:
            return N("cpp", L, lignes=L.cpp[0], glob=L.cpp[1])
        T = L.toks
        w0, w1 = mot(T, 0), mot(T, 1)

        # ---------- affichage
        if w0 in ("ecrire", "afficher", "montrer", "dire"):
            return self.ecrire(L)
        if w0 == "calculer":
            k = trouver(T, {"dans"}, 1, dernier=True)
            if k is not None and k == len(T) - 2:
                return N("assigner", L, cible=T[k + 1:], val=T[1:k])
            return N("ecrire", L, parts=[("expr", T[1:])], nl=True)

        # ---------- conditions
        if w0 == "si":
            return self.si(L)

        # ---------- boucles
        if w0 == "tant" and w1 == "que":
            fin = len(T) - 1 if mot(T, -1) == "faire" else len(T)
            return N("tantque", L, cond=T[2:fin], corps=self.jusqu_a_fin(L, "tant que"))
        if (w0 == "repeter" and (w1 in ("toujours", "indefiniment") or [x.v for x in T[1:]] in (["a", "infini"], ["sans", "fin"], ["pour", "toujours"]))) \
                or [x.v for x in T] in (["boucle", "infinie"], ["pour", "toujours"], ["en", "boucle"], ["toujours"]):
            return N("toujours", L, corps=self.jusqu_a_fin(L, "répéter toujours"))
        if w0 == "repeter":
            if mot(T, -1) != "fois":
                L.err("écris « répéter 10 fois » ou « répéter toujours »")
            return N("repeter", L, n=T[1:-1], corps=self.jusqu_a_fin(L, "répéter"))
        if w0 == "pour" and w1 == "chaque":
            k = trouver(T, {"dans", "de"}, 2)
            if k is None or k != 3 or T[2].k != "mot":
                L.err("écris « pour chaque note dans notes »")
            return N("pourchaque", L, var=T[2].v, src=T[k + 1:], corps=self.jusqu_a_fin(L, "pour chaque"))
        if w0 == "pour":
            if len(T) < 2 or T[1].k != "mot":
                L.err("écris « pour i de 1 à 10 »")
            j = 2 + (mot(T, 2) == "allant")
            if mot(T, j) != "de":
                L.err("écris « pour i de 1 à 10 »")
            ka = trouver(T, {"a", "jusque"}, j + 1)
            if ka is None:
                L.err("il manque « à » : « pour i de 1 à 10 »")
            fin = len(T) - 1 if mot(T, -1) == "faire" else len(T)
            kp = trouver(T, {"pas"}, ka)
            debut_b = ka + 1 + (mot(T, ka + 1) == "a")
            if kp is not None:
                b = T[debut_b:kp - (mot(T, kp - 1) == "par")]
                pas = T[kp + 1 + (mot(T, kp + 1) == "de"):fin]
            else:
                b, pas = T[debut_b:fin], None
            return N("pour", L, var=T[1].v, a=T[j + 1:ka], b=b, pas=pas, corps=self.jusqu_a_fin(L, "pour"))
        if w0 == "sortir" or (w0 in ("arreter", "casser") and w1 == "boucle"):
            return N("sortir", L)
        if w0 == "continuer" or (w0 == "passer" and w1 == "suivant"):
            return N("continuer", L)
        if w0 in ("arreter", "terminer", "quitter") and (w1 in (None, "programme")):
            return N("stop", L)

        # ---------- fonctions et types
        if w0 in ("fonction", "methode", "procedure"):
            return self.fonction(L)
        if w0 in ("type", "structure", "classe", "objet"):
            return self.type_(L)
        if w0 == "essayer":
            corps, fin = self.bloc()
            if fin is None:
                L.err("le bloc « essayer » n'a pas de « fin »")
            self.i += 1
            if mot(fin.toks, 0) == "fin":
                fin.err("après « essayer », écris « sinon » puis ce qu'il faut faire en cas d'erreur, puis « fin »")
            secours = self.jusqu_a_fin(fin, "sinon (en cas d'erreur)")
            return N("essayer", L, corps=corps, secours=secours)
        if w0 in ("retourner", "renvoyer", "rendre"):
            return N("retour", L, val=T[1:] or None)
        if w0 == "erreur":
            return N("erreur", L, val=T[1:])
        if w0 == "verifier":
            k = trouver(T, {"sinon"}, 1)
            return N("verifier", L, cond=T[1:k] if k else T[1:], msg=T[k + 1:] if k else None)

        # ---------- modules et C++
        if w0 in ("utiliser", "inclure", "importer"):
            j = 1 + (w1 in ("bibliotheque", "fichier", "module"))
            if len(T) != j + 1 or T[j].k != "txt":
                L.err('écris « utiliser la bibliothèque "Servo.h" » ou « utiliser "outils.parle" »')
            nom = T[j].v
            if nom.endswith(".h") or nom.endswith(".hpp") or w1 == "bibliotheque" and not self.trouver_module(nom):
                return N("inclure", L, nom=nom)
            return self.module(L, nom)

        # ---------- variables / constantes
        if w0 == "constante":
            k = trouver_sym(T, "=") or trouver(T, {"vaut"})
            if k is None or k != 2 or T[1].k != "mot":
                L.err("écris « constante MAXIMUM = 100 »")
            return N("decl", L, nom=T[1].v, type=None, val=T[3:], const=True)
        if w0 == "demander":
            return self.demander(L)
        if w0 == "mettre":
            k = trouver(T, {"en"}, 1)
            if k is not None and mot(T, k + 1) in ("sortie", "entree"):
                return self.mode(L, T[1:k], T[k + 1:])
            k = trouver(T, {"dans", "a"}, 1, dernier=True)
            if k is None:
                L.err("écris « mettre 5 dans x »")
            return N("assigner", L, cible=T[k + 1:], val=T[1:k])

        # ---------- électronique
        if w0 in ("broche", "pin", "led"):
            k = trouver(T, {"en"})
            if k is not None:
                return self.mode(L, T[:k], T[k + 1:])
        if w0 in ("configurer",):
            k = trouver(T, {"en"})
            if k is not None:
                return self.mode(L, T[1:k], T[k + 1:])
        if w0 in ("allumer", "eteindre"):
            return N("ecrire_broche", L, broche=self.broche(T[1:], L), val="haut" if w0 == "allumer" else "bas")
        if w0 in ("basculer", "inverser") and w1 in ("broche", "pin", "led"):
            return N("basculer", L, broche=self.broche(T[1:], L))
        if w0 == "lire" and w1 in ("broche", "pin", "led", "fichier", "ligne"):
            k = trouver(T, {"dans"}, 1, dernier=True)
            if k is None:
                L.err("écris « lire broche A0 dans valeur »")
            return N("assigner", L, cible=T[k + 1:], val=T[:k])
        if w0 == "attendre":
            v, u = self.duree(T[1:], L)
            if not v:
                L.err("combien de temps ? ex : « attendre 500 ms »")
            return N("attendre", L, val=v, facteur=u)
        if w0 == "jouer":
            ks = trouver(T, {"sur"})
            if ks is None:
                L.err("écris « jouer note 440 sur broche 8 pendant 200 ms »")
            j = 1 + (mot(T, 1) in ("note", "son", "frequence"))
            kp = trouver(T, {"pendant"}, ks)
            dur = self.duree(T[kp + 1:], L, "pendant") if kp else None
            return N("son", L, freq=T[j:ks], broche=self.broche(T[ks + 1:kp] if kp else T[ks + 1:], L), duree=dur)
        if w0 in ("arreter", "couper") and w1 == "son":
            j = 2 + (mot(T, 2) == "sur")
            return N("silence", L, broche=self.broche(T[j:], L))
        if w0 == "quand":
            k = trouver(T, {"passe", "change"}, 1)
            if k is None:
                L.err("écris « quand broche 2 passe à bas » / « passe à haut » / « change »")
            if T[k].v == "change":
                front = "CHANGE"
            else:
                f = [x.v for x in T[k + 1:]]
                front = {"bas": "FALLING", "haut": "RISING"}.get(f[-1] if f else "", None)
                if not front:
                    L.err("précise le front : « passe à bas », « passe à haut » ou « change »")
            return N("interruption", L, broche=self.broche(T[1:k], L), front=front,
                     corps=self.jusqu_a_fin(L, "quand"))
        if w0 in ("toutes", "tous", "chaque") and T and T[-1].v in UNITES:
            v, u = self.duree(T[1:], L, "toutes les")
            return N("tache", L, val=v, facteur=u, corps=self.jusqu_a_fin(L, "toutes les"))
        if (w0 == "port" and w1 == "serie") or (w0 == "vitesse" and w1 == "serie"):
            v = [t for t in T[2:] if not (t.k == "mot" and t.v in ("a", "de", "bauds", "baud"))]
            return N("serie", L, val=v)

        # ---------- opérations sur les variables
        if w0 == "ajouter":
            k = trouver(T, {"a", "dans"}, 1, dernier=True)
            if k is None:
                L.err("écris « ajouter 5 à total » ou « ajouter 12 à notes »")
            if mot(T, k + 1) == "fichier":
                return N("fichier_ecrire", L, val=T[1:k], nom=T[k + 2:], ajout=True)
            return N("ajouter", L, val=T[1:k], cible=T[k + 1:])
        if w0 in ("retirer", "enlever", "supprimer", "soustraire"):
            if w1 == "element":
                k = trouver(T, {"de", "dans"}, 2, dernier=True)
                return N("retirer_elem", L, idx=T[2:k], cible=T[k + 1:])
            k = trouver(T, {"de", "a", "dans"}, 1, dernier=True)
            if k is None:
                L.err("écris « retirer 2 de total » ou « retirer élément 3 de notes »")
            debut = 2 if w1 == "cle" else 1
            return N("retirer", L, val=T[debut:k], cible=T[k + 1:])
        if w0 == "inserer":
            ka = trouver(T, {"a", "en"}, 1)
            kd = trouver(T, {"dans"}, 1, dernier=True)
            if ka is None or kd is None or mot(T, ka + 1) != "position":
                L.err("écris « insérer 7 à la position 2 dans notes »")
            return N("inserer", L, val=T[1:ka], pos=T[ka + 2:kd], cible=T[kd + 1:])
        if w0 == "vider":
            return N("vider", L, cible=T[1:])
        if w0 == "trier":
            kp = trouver(T, {"par", "selon"}, 1)
            kd = trouver(T, {"dans", "en", "ordre", "decroissant"}, 1)
            fin = min(x for x in (kp, kd, len(T)) if x is not None)
            dec = any(t.v == "decroissant" for t in T)
            champ = T[kp + 1].v if kp is not None and kp + 1 < len(T) else None
            return N("trier", L, cible=T[1:fin], champ=champ, decroissant=dec)
        if w0 == "inverser":
            return N("inverser", L, cible=T[1:])
        if w0 in ("augmenter", "incrementer", "diminuer", "decrementer"):
            k = trouver(T, {"de"}, 1, dernier=True)
            op = "+" if w0 in ("augmenter", "incrementer") else "-"
            return N("modifier", L, op=op, cible=T[1:k] if k else T[1:], val=T[k + 1:] if k else None)
        if w0 in ("multiplier", "diviser"):
            k = trouver(T, {"par"}, 1, dernier=True)
            if k is None:
                L.err(f"écris « {w0} x par 2 »")
            return N("modifier", L, op="*" if w0 == "multiplier" else "/", cible=T[1:k], val=T[k + 1:])
        if w0 in ("appeler", "executer", "lancer"):
            return N("appel", L, expr=T[1:])

        # ---------- déclaration :  x est un entier [valant 5]
        if len(T) >= 3 and T[0].k == "mot" and w1 == "est":
            k = trouver(T, {"valant", "vaut", "initialise", "egal"}, 2)
            ks = trouver_sym(T, "=", 2)
            k = ks if k is None else k
            if k is not None:
                val = T[k + 1 + (mot(T, k + 1) == "a"):]
                return N("decl", L, nom=T[0].v, type=T[2:k], val=val, const=False)
            return N("decl", L, nom=T[0].v, type=T[2:], val=None, const=False)

        # ---------- x augmente de 2
        k = trouver(T, {"augmente", "diminue"})
        if k is not None and k > 0 and mot(T, k + 1) == "de":
            return N("modifier", L, op="+" if T[k].v == "augmente" else "-", cible=T[:k], val=T[k + 2:])

        # ---------- affectation :  x = 5   /   x vaut 5   /   x devient 5
        k = trouver_sym(T, "=")
        if k is not None:
            return N("assigner", L, cible=T[:k], val=T[k + 1:])
        k = trouver(T, {"vaut", "devient"})
        if k is not None:
            return N("assigner", L, cible=T[:k], val=T[k + 1:])
        k = trouver(T, {"prend"})
        if k is not None and mot(T, k + 1) == "valeur":
            return N("assigner", L, cible=T[:k], val=T[k + 2:])

        # ---------- appel de fonction seul
        return N("appel", L, expr=T)

    # ---- détails
    def ecrire(self, L):
        m = re.match(r"^\s*\S+\s*:(.*)$", L.texte)
        if m:
            brut = m.group(1).strip()
            if re.fullmatch(r'"(?:[^"\\]|\\.)*"', brut):
                brut = brut[1:-1]
            return N("ecrire", L, parts=self.gabarit(brut, L), nl=True)
        T = L.toks[1:]
        nl = True
        k = trouver(T, {"sans"})
        if k is not None and mot(T, k + 1) == "retour":
            j = k + 2
            while mot(T, j) in ("a", "ligne"):
                j += 1
            nl, T = False, (T[j:] if k == 0 else T[:k])
        k = trouver(T, {"sur"}, dernier=True)
        if k is not None and mot(T, k + 1) in ("broche", "pin", "led"):
            return N("ecrire_broche", L, broche=self.broche(T[k + 1:], L), val=T[:k])
        k = trouver(T, {"dans"}, dernier=True)
        if k is not None and mot(T, k + 1) == "fichier":
            return N("fichier_ecrire", L, val=T[:k], nom=T[k + 2:], ajout=False)
        if not T:
            return N("ecrire", L, parts=[], nl=nl)
        parts = decouper_virgules(T)
        for j, p in enumerate(parts):                 # « liste de 1, 2, 3 » garde ses virgules
            if mot(p, 0) == "liste" and mot(p, 1) == "de":
                parts = parts[:j] + [T[T.index(p[0]):]]
                break
        return N("ecrire", L, parts=[("expr", p) for p in parts], nl=nl)

    def gabarit(self, texte, L):
        """'Bonjour {nom} !' -> [('texte','Bonjour '), ('expr', toks), ('texte',' !')]"""
        texte = decoder_echappements(texte.replace("{{", "\\{").replace("}}", "\\}"))
        parts = []
        for i, morceau in enumerate(re.split(r"\{([^{}]*)\}", texte)):
            if i % 2:
                toks = tokeniser(morceau, L.num, L.fichier, L.langue)
                if not toks:
                    L.err("accolades vides { } : mets un nom de variable ou un calcul dedans")
                parts.append(("expr", toks))
            elif morceau:
                if "{" in morceau or "}" in morceau:
                    L.err("accolade { ou } mal fermée (pour écrire une accolade : {{ ou }})")
                parts.append(("texte", morceau))
        return parts

    def si(self, L):
        T = L.toks
        k = trouver(T, {"alors"}, 1)
        if k is not None and k < len(T) - 1:            # si COND alors ACTION  (sur une ligne)
            action = self.instruction(self.sous_ligne(L, T[k + 1].pos))
            sinon = []
            if self.i < len(self.lignes) and mot(self.lignes[self.i].toks, 0) == "sinon":
                S = self.lignes[self.i]
                self.i += 1
                if len(S.toks) > 1:                      # sinon ACTION  (une ligne)
                    sinon = [self.instruction(self.sous_ligne(S, S.toks[1].pos))]
                else:
                    sinon = self.jusqu_a_fin(S, "sinon")
            return N("si", L, branches=[(T[1:k], [action])], sinon=sinon)
        branches = []
        cond = T[1:k] if k is not None else T[1:]
        while True:
            corps, fin = self.bloc()
            branches.append((cond, corps))
            if fin is None:
                L.err("le « si » commencé ici n'a pas de « fin »")
            self.i += 1
            F = fin.toks
            if mot(F, 0) == "sinon" and mot(F, 1) == "si":
                ka = trouver(F, {"alors"}, 2)
                cond = F[2:ka] if ka is not None else F[2:]
                continue
            if mot(F, 0) == "sinon":
                if len(F) > 1:
                    action = self.instruction(self.sous_ligne(fin, F[1].pos))
                    sinon = [action]
                    corps2, fin2 = self.bloc()
                    if fin2 is None or mot(fin2.toks, 0) != "fin":
                        L.err("le « si » commencé ici n'a pas de « fin »")
                    self.i += 1
                    return N("si", L, branches=branches, sinon=sinon + corps2)
                return N("si", L, branches=branches, sinon=self.jusqu_a_fin(fin, "sinon"))
            return N("si", L, branches=branches, sinon=[])

    def fonction(self, L):
        T = L.toks
        if len(T) < 2 or T[1].k != "mot":
            L.err("écris « fonction aire prend largeur décimal, hauteur décimal renvoie décimal »")
        nom = T[1].v
        reste = T[2:]
        ret = None
        kr = trouver(reste, {"renvoie", "retourne", "donne", "rend"})
        if kr is not None:
            ret = reste[kr + 1:]
            reste = reste[:kr]
        params = []
        if reste and reste[0].k == "sym" and reste[0].v == "(":
            if reste[-1].k != "sym" or reste[-1].v != ")":
                L.err("parenthèse non fermée")
            reste = reste[1:-1]
        elif reste and mot(reste, 0) in ("prend", "avec", "recoit", "qui"):
            reste = reste[1 + (mot(reste, 0) == "qui" and mot(reste, 1) == "prend"):]
        elif reste:
            L.err("après le nom de la fonction : « prend a entier, b entier » puis « renvoie entier »")
        if reste:
            groupes = []
            for g in decouper_virgules(reste):
                k = trouver(g, {"et"})
                while k is not None and k + 1 < len(g) and g[k + 1].k == "mot" and g[k + 1].v not in TYPES_BASE:
                    groupes.append(g[:k])
                    g = g[k + 1:]
                    k = trouver(g, {"et"})
                groupes.append(g)
            for g in groupes:
                g = [t for t in g if not (t.k == "mot" and t.v in ("en", "de", "type", "comme"))] if len(g) > 2 and mot(g, 1) in ("en", "de", "type", "comme") else g
                if len(g) < 2 or g[0].k != "mot":
                    L.err(f"chaque paramètre doit avoir un type : « {' '.join(t.raw for t in g)} entier »")
                params.append((g[0].v, g[1:]))
        corps = self.jusqu_a_fin(L, f"fonction {nom}")
        return N("fonction", L, nom=nom, params=params, ret=ret, corps=corps)

    def type_(self, L):
        T = L.toks
        if len(T) != 2 or T[1].k != "mot":
            L.err("écris « type Point » puis les champs, puis « fin »")
        champs, methodes = [], []
        while True:
            if self.i >= len(self.lignes):
                L.err(f"le type « {T[1].raw} » n'a pas de « fin »")
            C = self.lignes[self.i]
            self.i += 1
            CT = C.toks
            if mot(CT, 0) == "fin":
                break
            if mot(CT, 0) in ("fonction", "methode"):
                methodes.append(self.fonction(C))
                continue
            if len(CT) >= 2 and CT[0].k == "mot":
                j = 1 + (mot(CT, 1) in ("est", "a"))
                k = trouver(CT, {"valant", "vaut"}, j)
                ks = trouver_sym(CT, "=", j)
                k = ks if k is None else k
                champs.append((CT[0].v, CT[j:k] if k else CT[j:], CT[k + 1:] if k else None, C))
                continue
            C.err("dans un type : « x est un décimal » ou une « fonction »")
        return N("type", L, nom=T[1].v, nom_affiche=T[1].raw, champs=champs, methodes=methodes)

    def demander(self, L):
        T = L.toks[1:]
        typ = None
        if T and mot(T, 0) in TYPES_BASE:
            typ = TYPES_BASE[T[0].v]
            T = T[1:]
        elif mot(T, 0) == "nombre":
            typ = "decimal"
            T = T[1:]
        q = None
        if T and T[0].k == "txt":
            q = T[0]
            T = T[1:]
        if T and mot(T, 0) in ("dans", "pour"):
            T = T[1:]
        if not T:
            L.err('écris « demander un entier "Ton âge ? " dans age »')
        return N("demander", L, type=typ, question=q, cible=T)

    def mode(self, L, Tb, Tm):
        b = self.broche(Tb, L)
        m = [t.v for t in Tm]
        if m[:1] == ["sortie"]:
            mode = "OUTPUT"
        elif m[:1] == ["entree"]:
            mode = "INPUT_PULLUP" if any(x.startswith("pull") or x == "resistance" for x in m) else "INPUT"
        else:
            L.err("écris « broche 13 en sortie » ou « broche 2 en entrée [avec pullup] »")
        return N("mode", L, broche=b, mode=mode)

    def trouver_module(self, nom):
        """Cherche d'abord à côté du programme, puis dans la bibliothèque standard."""
        if not nom.endswith(".parle"):
            nom += ".parle"
        for dossier in (os.path.dirname(os.path.abspath(self.fichier)), os.path.join(ICI, "biblio")):
            chemin = os.path.join(dossier, nom)
            if os.path.exists(chemin):
                return chemin
        return None

    def module(self, L, nom):
        chemin = self.trouver_module(nom)
        if chemin is None:
            dispo = sorted(f[:-6] for f in os.listdir(os.path.join(ICI, "biblio")) if f.endswith(".parle"))
            L.err(f"module « {nom} » introuvable (ni à côté du programme, ni dans la bibliothèque standard : "
                  f"{', '.join(dispo)})")
        if os.path.abspath(chemin) in self.deja:
            return []
        with open(chemin, encoding="utf-8") as f:
            a = Analyseur(f.read(), chemin, self.deja)
        return a.programme()


# ============================================================================
#  Types
# ============================================================================
ENT, DEC, TXT, BOOL, RIEN = "entier", "decimal", "texte", "booleen", "rien"


def est_liste(t):
    return isinstance(t, tuple) and t[0] == "liste"


def est_struct(t):
    return isinstance(t, tuple) and t[0] == "type"


def est_dico(t):
    return isinstance(t, tuple) and t[0] == "dico"


def est_num(t):
    return t in (ENT, DEC)


class InfoType:
    def __init__(self, nom, affiche, node):
        self.nom, self.affiche, self.node = nom, affiche, node
        self.champs = {}      # nom -> type
        self.ordre = []
        self.defauts = {}
        self.methodes = {}


class InfoFonction:
    def __init__(self, nom, params, ret, node, type_=None):
        self.nom, self.params, self.ret, self.node, self.type_ = nom, params, ret, node, type_


class R:
    """Résultat d'une expression : code C++ + type."""

    def __init__(self, code, t, lv=False, appel=False, ecriture=None):
        self.code, self.t, self.lv, self.appel = code, t, lv, appel
        self.ecriture = ecriture      # code à utiliser quand on RANGE une valeur (dictionnaire : crée la clé)


# ============================================================================
#  Expressions
# ============================================================================
FONCS_UN = {
    "racine": "racine", "carre": "carre", "cube": "cube", "absolu": "absolu", "arrondi": "arrondi",
    "sinus": "sin", "cosinus": "cos", "tangente": "tan", "logarithme": "log", "exponentielle": "exp",
    "factorielle": "fact", "majuscules": "maj", "minuscules": "min", "taille": "taille", "longueur": "taille",
    "somme": "somme", "moyenne": "moyenne", "minimum": "minimum", "maximum": "maximum",
    "premier": "premier", "dernier": "dernier", "nettoyer": "nettoyer", "texte": "entexte",
    "arctangente": "atan", "arcsinus": "asin", "arccosinus": "acos",
}
DEUX_MOTS = {("valeur", "absolue"): "absolu", ("racine", "carree"): "racine", ("partie", "entiere"): "partie",
             ("nombre", "elements"): "taille", ("premier", "element"): "premier", ("dernier", "element"): "dernier",
             ("logarithme", "neperien"): "logarithme"}


class Expr:
    def __init__(self, comp, toks, L):
        self.c, self.T, self.L, self.i = comp, toks, L, 0

    # -- outils
    def err(self, msg):
        self.L.err(msg)

    def pk(self, d=0):
        j = self.i + d
        return self.T[j] if j < len(self.T) else None

    def m(self, d=0):
        t = self.pk(d)
        return t.v if t is not None and t.k == "mot" else None

    def s(self, d=0):
        t = self.pk(d)
        return t.v if t is not None and t.k == "sym" else None

    def prendre_mot(self, *mots):
        if self.m() in mots:
            self.i += 1
            return True
        return False

    def attendre_mot(self, mot_, msg):
        if not self.prendre_mot(mot_):
            self.err(msg)

    def tout(self):
        if not self.T:
            self.err("il manque une valeur ou un calcul")
        r = self.ou()
        if self.i < len(self.T):
            t = self.T[self.i]
            self.err(f"je ne comprends pas la suite à partir de « {self.L.texte[t.pos:] if t.pos < len(self.L.texte) else t.raw} »")
        return r

    def lit(self, n):
        return self.c.lit(n)

    # -- niveaux de priorité
    def ou(self):
        a = self.et()
        while self.prendre_mot("ou") or self.prendre_sym("||"):
            b = self.et()
            self.bool2(a, b, "ou")
            a = R(f"({a.code} || {b.code})", BOOL)
        return a

    def et(self):
        a = self.non()
        while self.prendre_mot("et") or self.prendre_sym("&&"):
            b = self.non()
            self.bool2(a, b, "et")
            a = R(f"({a.code} && {b.code})", BOOL)
        return a

    def prendre_sym(self, s):
        if self.s() == s:
            self.i += 1
            return True
        return False

    def bool2(self, a, b, op):
        if a.t != BOOL or b.t != BOOL:
            self.err(f"« {op} » relie deux conditions (vrai/faux), pas un {self.c.nom_t(a.t if a.t != BOOL else b.t)}")

    def non(self):
        if self.prendre_mot("non") or self.prendre_sym("!"):
            a = self.non()
            if a.t != BOOL:
                self.err("« non » s'applique à une condition (vrai/faux)")
            return R(f"(!{a.code})", BOOL)
        return self.comparaison()

    def comparaison(self):
        a = self.addition()
        neg = False
        if self.m() == "n" and self.m(1) == "est":
            self.i += 1
            neg = True
        if self.m() == "ne" and self.m(1) == "contient":
            self.i += 1
            neg = True
        sym = self.s()
        if sym in ("=", "==", "!=", "<", ">", "<=", ">="):
            self.i += 1
            b = self.addition()
            return self.cmp(a, {"=": "==", "==": "=="}.get(sym, sym), b, neg)
        if self.prendre_mot("vaut"):
            return self.cmp(a, "==", self.addition(), neg)
        if self.prendre_mot("contient"):
            self.prendre_mot("pas")
            return self.contient(a, self.addition(), neg)
        avait_est = self.prendre_mot("est")
        if avait_est and self.prendre_mot("pas"):
            neg = True
        op = self.op_comparaison()
        if op:
            if op == "pair":
                self.num1(a, ENT, "« est pair »")
                return R(f"({'!' if neg else ''}({a.code} % 2 == 0))", BOOL)
            if op == "impair":
                self.num1(a, ENT, "« est impair »")
                return R(f"({'!' if neg else ''}({a.code} % 2 != 0))", BOOL)
            if op == "vide":
                if a.t == TXT:
                    return R(f"({a.code}.n {'!' if neg else '='}= 0)", BOOL)
                if est_liste(a.t):
                    return R(f"({a.code}.n {'!' if neg else '='}= 0)", BOOL)
                if est_dico(a.t):
                    return R(f"({a.code}.cles.n {'!' if neg else '='}= 0)", BOOL)
                self.err("« est vide » s'applique à un texte ou une liste")
            if op == "entre":
                x = self.addition()
                self.attendre_mot("et", "écris « x est entre 1 et 10 »")
                y = self.addition()
                for v in (a, x, y):
                    if not est_num(v.t):
                        self.err("« est entre » compare des nombres")
                return R(f"({'!' if neg else ''}({a.code} >= {x.code} && {a.code} <= {y.code}))", BOOL)
            if op == "multiple":
                b = self.addition()
                self.num1(a, ENT, "« multiple de »")
                self.num1(b, ENT, "« multiple de »")
                return R(f"({'!' if neg else ''}(pa_mod({a.code}, {b.code}, {self.L.num}) == 0))", BOOL)
            return self.cmp(a, op, self.addition(), neg)
        if avait_est:
            if self.m() in ("vrai", "faux"):
                v = self.m() == "vrai"
                self.i += 1
                if a.t != BOOL:
                    self.err("« est vrai/faux » s'applique à une condition")
                return R(f"({'!' if (v == neg) else ''}{a.code})", BOOL)
            return self.cmp(a, "==", self.addition(), neg)
        if neg:
            self.err("négation incomplète : « n'est pas égal à », « ne contient pas »...")
        return a

    def op_comparaison(self):
        w = [self.m(d) for d in range(5)]

        def eat(n, op):
            self.i += n
            return op
        if w[0] == "egal" and w[1] == "a":
            return eat(2, "==")
        if w[0] == "different" and w[1] == "de":
            return eat(2, "!=")
        for mots, op in ((("superieur",), ">"), (("plus", "grand"), ">"), (("inferieur",), "<"), (("plus", "petit"), "<")):
            n = len(mots)
            if tuple(w[:n]) == mots:
                if w[n] == "ou" and w[n + 1] == "egal" and w[n + 2] in ("a", "que"):
                    return eat(n + 3, op + "=")
                if w[n] in ("a", "que"):
                    return eat(n + 1, op)
        if w[0] in ("pair", "impair", "vide"):
            return eat(1, w[0])
        if w[0] == "entre":
            return eat(1, "entre")
        if w[0] == "multiple" and w[1] == "de":
            return eat(2, "multiple")
        if w[0] == "divisible" and w[1] == "par":
            return eat(2, "multiple")
        return None

    def num1(self, a, t, quoi):
        if a.t != t:
            self.err(f"{quoi} demande un {self.c.nom_t(t)}, pas un {self.c.nom_t(a.t)}")

    def cmp(self, a, op, b, neg):
        if est_num(a.t) and est_num(b.t):
            pass
        elif a.t == b.t and (a.t == TXT or (op in ("==", "!=") and (a.t == BOOL or est_struct(a.t) or est_liste(a.t)))):
            pass
        else:
            self.err(f"impossible de comparer un {self.c.nom_t(a.t)} et un {self.c.nom_t(b.t)}")
        code = f"({a.code} {op} {b.code})"
        return R(f"(!{code})" if neg else code, BOOL)

    def contient(self, a, b, neg):
        if a.t == TXT:
            if b.t != TXT:
                self.err("un texte ne peut contenir qu'un texte")
            code = f"pa_contient_texte({a.code}, {b.code})"
        elif est_liste(a.t):
            code = f"{a.code}.contient({self.c.conv(b, a.t[1], self.L, 'l’élément cherché')})"
        elif est_dico(a.t):
            code = f"{a.code}.contient({self.c.conv(b, a.t[1], self.L, 'la clé cherchée')})"
        else:
            self.err("« contient » s'applique à un texte ou une liste")
        return R(f"(!{code})" if neg else code, BOOL)

    def addition(self):
        a = self.multiplication()
        while True:
            if self.m() == "plus" and self.m(1) in ("grand", "petit"):
                return a
            if self.prendre_mot("plus") or self.prendre_sym("+"):
                b = self.multiplication()
                a = self.plus(a, b)
            elif self.prendre_mot("moins") or self.prendre_sym("-"):
                b = self.multiplication()
                a = self.arith(a, "-", b, "moins")
            else:
                return a

    def plus(self, a, b):
        if a.t == TXT or b.t == TXT:
            return R(f"({self.c.en_texte(a)} + {self.c.en_texte(b)})", TXT)
        if est_liste(a.t) and a.t == b.t:
            return R(f"({a.code} + {b.code})", a.t)
        return self.arith(a, "+", b, "plus")

    def arith(self, a, op, b, nom):
        if not (est_num(a.t) and est_num(b.t)):
            self.err(f"« {nom} » demande deux nombres (ici : {self.c.nom_t(a.t)} et {self.c.nom_t(b.t)})")
        t = DEC if DEC in (a.t, b.t) else ENT
        return R(f"({a.code} {op} {b.code})", t)

    def multiplication(self):
        a = self.puissance()
        while True:
            if self.prendre_mot("fois") or self.prendre_sym("*"):
                a = self.arith(a, "*", self.puissance(), "fois")
            elif self.m() == "multiplie" and self.m(1) == "par":
                self.i += 2
                a = self.arith(a, "*", self.puissance(), "multiplié par")
            elif self.m() == "divise" and self.m(1) == "entierement" and self.m(2) == "par":
                self.i += 3
                b = self.puissance()
                self.num1(a, ENT, "la division entière")
                self.num1(b, ENT, "la division entière")
                a = R(f"pa_div_ent({a.code}, {b.code}, {self.L.num})", ENT)
            elif (self.m() == "divise" and self.m(1) == "par") or self.s() == "/":
                self.i += 2 if self.s() != "/" else 1
                b = self.puissance()
                self.arith(a, "/", b, "divisé par")
                a = R(f"pa_div({self.c.conv(a, DEC, self.L)}, {self.c.conv(b, DEC, self.L)}, {self.L.num})", DEC)
            elif self.prendre_mot("modulo") or self.prendre_sym("%"):
                b = self.puissance()
                self.num1(a, ENT, "modulo")
                self.num1(b, ENT, "modulo")
                a = R(f"pa_mod({a.code}, {b.code}, {self.L.num})", ENT)
            else:
                return a

    def puissance(self):
        a = self.unaire()
        if self.prendre_mot("puissance", "exposant") or self.prendre_sym("^") or self.prendre_sym("**"):
            b = self.puissance()
            if not (est_num(a.t) and est_num(b.t)):
                self.err("« puissance » demande deux nombres")
            if a.t == ENT and b.t == ENT:
                return R(f"pa_puiss_ent({a.code}, {b.code}, {self.L.num})", ENT)
            return R(f"pow({self.c.conv(a, DEC, self.L)}, {self.c.conv(b, DEC, self.L)})", DEC)
        return a

    def unaire(self):
        if self.prendre_sym("-") or self.prendre_mot("moins"):
            a = self.unaire()
            if not est_num(a.t):
                self.err("le signe moins s'applique à un nombre")
            return R(f"(-{a.code})", a.t)
        return self.postfixe()

    def argument(self):
        """argument d'une fonction écrite avec « de » : se lie fort (racine de x plus 1 = (racine de x) plus 1)."""
        if self.prendre_sym("-") or self.prendre_mot("moins"):
            a = self.argument()
            if not est_num(a.t):
                self.err("le signe moins s'applique à un nombre")
            return R(f"(-{a.code})", a.t)
        return self.postfixe(conversion=False)

    def postfixe(self, conversion=True):
        a = self.primaire()
        while True:
            if self.s() == "." and self.pk(1) is not None and self.pk(1).k == "mot":
                self.i += 1
                nom = self.T[self.i].v
                self.i += 1
                a = self.membre(a, nom)
            elif self.s() == "[":
                self.i += 1
                idx = self.ou()
                if not self.prendre_sym("]"):
                    self.err("crochet ] manquant")
                a = self.indexer(a, idx)
            elif conversion and self.m() == "en" and (self.m(1) in TYPES_BASE or self.m(1) == "nombre"):
                self.i += 1
                cible = TYPES_BASE.get(self.m(), DEC)
                self.i += 1
                a = self.convertir(a, cible)
            else:
                return a

    def convertir(self, a, cible):
        n = self.L.num
        if cible == TXT:
            return R(self.c.en_texte(a), TXT)
        if a.t == cible:
            return a
        if cible == ENT:
            if a.t == DEC:
                return R(f"((ent)({a.code}))", ENT)
            if a.t == TXT:
                return R(f"pa_en_entier({a.code}, {n})", ENT)
            if a.t == BOOL:
                return R(f"((ent)({a.code}))", ENT)
        if cible == DEC:
            if a.t == ENT:
                return R(f"((dec)({a.code}))", DEC)
            if a.t == TXT:
                return R(f"pa_en_decimal({a.code}, {n})", DEC)
        if cible == BOOL and a.t == TXT:
            return R(f"pa_en_booleen({a.code}, {n})", BOOL)
        self.err(f"impossible de convertir un {self.c.nom_t(a.t)} en {self.c.nom_t(cible)}")

    def indexer(self, a, idx):
        if est_dico(a.t):
            k = self.c.conv(idx, a.t[1], self.L, "la clé")
            return R(f"{a.code}.at({k}, {self.L.num})", a.t[2], lv=a.lv,
                     ecriture=f"{a.ecriture or a.code}.ref({k})" if a.lv else None)
        if idx.t != ENT:
            self.err("la position d'un élément doit être un entier")
        if est_liste(a.t):
            return R(f"{a.code}.at({idx.code}, {self.L.num})", a.t[1], lv=a.lv,
                     ecriture=f"{a.ecriture}.at({idx.code}, {self.L.num})" if a.ecriture else None)
        if a.t == TXT:
            return R(f"pa_caractere({a.code}, {idx.code}, {self.L.num})", TXT)
        self.err(f"on ne peut prendre un élément que d'une liste ou d'un texte, pas d'un {self.c.nom_t(a.t)}")

    def membre(self, obj, nom):
        if not est_struct(obj.t):
            self.err(f"« {nom} » : un {self.c.nom_t(obj.t)} n'a pas de champ")
        ti = self.c.types[obj.t[1]]
        if nom in ti.champs:
            return R(f"{obj.code}.c_{nom}", ti.champs[nom], lv=obj.lv,
                     ecriture=f"{obj.ecriture}.c_{nom}" if obj.ecriture else None)
        if nom in ti.methodes:
            f = ti.methodes[nom]
            args = self.args(f)
            return R(f"{obj.code}.m_{nom}({args})", f.ret, appel=True)
        sug = difflib.get_close_matches(nom, list(ti.champs) + list(ti.methodes), 1)
        self.err(f"le type {ti.affiche} n'a pas de champ « {nom} »" + (f" (tu voulais dire « {sug[0]} » ?)" if sug else ""))

    def args(self, f):
        """Arguments d'un appel : f(a, b)  |  f avec a, b  |  f de a"""
        vals = []
        if self.s() == "(":
            self.i += 1
            if self.s() != ")":
                while True:
                    vals.append(self.ou())
                    if self.prendre_sym(","):
                        continue
                    break
            if not self.prendre_sym(")"):
                self.err("parenthèse ) manquante dans l'appel")
        elif f.params and self.prendre_mot("avec"):
            while True:
                vals.append(self.addition())
                if not self.prendre_sym(","):
                    break
        elif f.params and self.prendre_mot("de"):
            vals.append(self.argument())
        if len(vals) != len(f.params):
            self.err(f"« {f.nom} » attend {len(f.params)} valeur(s) ({', '.join(p for p, _ in f.params) or 'aucune'}), "
                     f"tu en donnes {len(vals)}")
        return ", ".join(self.c.conv(v, t, self.L, f"le paramètre « {p} »") for v, (p, t) in zip(vals, f.params))

    def liste_valeurs(self, fin=None):
        vals = []
        while True:
            vals.append(self.ou() if fin else self.addition())
            if not self.prendre_sym(","):
                break
        if fin and not self.prendre_sym(fin):
            self.err(f"« {fin} » manquant")
        return vals

    def construire_liste(self, vals):
        t = vals[0].t
        for v in vals[1:]:
            if v.t != t:
                if est_num(v.t) and est_num(t):
                    t = DEC
                else:
                    self.err(f"une liste ne peut pas mélanger {self.c.nom_t(t)} et {self.c.nom_t(v.t)}")
        lt = ("liste", t)
        code = f"{self.c.ctype(lt)}()" + "".join(f".ajouter({self.c.conv(v, t, self.L)})" for v in vals)
        return R(code, lt)

    # -- valeurs de base
    def primaire(self):
        t = self.pk()
        if t is None:
            self.err("il manque une valeur à la fin de la phrase")
        n = self.L.num
        if t.k == "nb":
            self.i += 1
            v = t.v
            if v.lower().startswith(("0x", "0b")):
                return R(self.lit(int(v, 0)), ENT)
            if "." in v:
                return R(v, DEC)
            return R(self.lit(int(v)), ENT)
        if t.k == "txt":
            self.i += 1
            parts = Analyseur.gabarit(None, t.v, self.L)
            if not parts:
                return R('Texte("")', TXT)
            return R(self.c.assembler(parts, self.L), TXT)
        if t.k == "sym":
            if t.v == "(":
                self.i += 1
                a = self.ou()
                if not self.prendre_sym(")"):
                    self.err("parenthèse ) manquante")
                return R(f"({a.code})", a.t, a.lv)
            if t.v == "[":
                self.i += 1
                if self.prendre_sym("]"):
                    self.err("liste vide : précise le type, ex : « liste vide de entiers »")
                return self.construire_liste(self.liste_valeurs("]"))
            self.err(f"symbole inattendu « {t.v} »")
        w = t.v
        w1 = self.m(1)
        # constantes
        if w in ("vrai", "faux"):
            self.i += 1
            return R("true" if w == "vrai" else "false", BOOL)
        if w in ("haut", "allume", "appuye"):
            self.i += 1
            return R(self.lit(1), ENT)
        if w in ("bas", "eteint", "relache"):
            self.i += 1
            return R(self.lit(0), ENT)
        if w == "pi" and not self.c.connue(w):
            self.i += 1
            return R("3.14159265358979323846", DEC)
        if w in ("moi", "ce", "lui") and self.c.portee.type_:
            self.i += 1
            return R("(*this)", ("type", self.c.portee.type_.nom))
        # hasard
        if w in ("nombre", "hasard", "aleatoire", "a") and "entre" in [self.m(d) for d in range(4)] and "hasard" in [self.m(d) for d in range(4)] + ["hasard" if w == "aleatoire" else ""]:
            while self.m() != "entre":
                self.i += 1
            self.i += 1
            a = self.addition()
            self.attendre_mot("et", "écris « au hasard entre 1 et 6 »")
            b = self.addition()
            return R(f"pa_hasard({self.c.conv(a, ENT, self.L)}, {self.c.conv(b, ENT, self.L)}, {n})", ENT)
        if w == "temps" and w1 == "ecoule":
            self.i += 2
            return R("pa_temps_ms()", ENT)
        # plus grand / plus petit entre a et b
        if w == "plus" and w1 in ("grand", "petit") and self.m(2) == "entre":
            self.i += 3
            a = self.addition()
            self.attendre_mot("et", "écris « plus grand entre a et b »")
            b = self.addition()
            if not (est_num(a.t) and est_num(b.t)):
                self.err("« plus grand entre » compare deux nombres")
            t_ = DEC if DEC in (a.t, b.t) else ENT
            f = ("pa_max_" if w1 == "grand" else "pa_min_") + ("d" if t_ == DEC else "e")
            return R(f"{f}({self.c.conv(a, t_, self.L)}, {self.c.conv(b, t_, self.L)})", t_)
        # lectures
        if w == "lire":
            self.i += 1
            if self.prendre_mot("fichier"):
                f = self.argument()
                self.c.pc_seulement(self.L, "les fichiers")
                return R(f"pa_lire_fichier({self.c.conv(f, TXT, self.L)}, {n})", TXT)
            if self.prendre_mot("ligne"):
                return R(f"pa_lire_ligne({n})", TXT)
            self.prendre_mot("broche", "pin")
            b = self.pk()
            if b is None:
                self.err("écris « lire broche A0 »")
            self.i += 1
            return R(self.c.lire_broche(b, self.L), ENT)
        if w == "fichier" and not self.c.connue(w):
            self.i += 1
            f = self.argument()
            self.attendre_mot("existe", "écris « fichier \"a.txt\" existe »")
            self.c.pc_seulement(self.L, "les fichiers")
            return R(f"pa_fichier_existe({self.c.conv(f, TXT, self.L)})", BOOL)
        # listes
        if w == "liste" and not self.c.connue(w):
            self.i += 1
            if self.prendre_mot("vide"):
                self.prendre_mot("de")
                lt = ("liste", self.c.type_depuis(self.T[self.i:], self.L))
                self.i = len(self.T)
                return R(f"{self.c.ctype(lt)}()", lt)
            if self.s() == "(":
                self.i += 1
                return self.construire_liste(self.liste_valeurs(")"))
            self.attendre_mot("de", "écris « liste de 1, 2, 3 » ou « liste vide de entiers »")
            if self.m() in TYPES_BASE or self.m() in self.c.types or self.m() == "liste":
                lt = ("liste", self.c.type_depuis(self.T[self.i:], self.L))
                self.i = len(self.T)
                return R(f"{self.c.ctype(lt)}()", lt)
            return self.construire_liste(self.liste_valeurs())
        # dictionnaires
        if w == "dictionnaire" and not self.c.connue(w):
            self.i += 1
            if self.prendre_mot("vide"):
                self.prendre_mot("de")
                dt = self.c.type_depuis([Tok("mot", "dictionnaire", 0, "dictionnaire")] + self.T[self.i:], self.L)
                self.i = len(self.T)
                return R(f"{self.c.ctype(dt)}()", dt)
            self.attendre_mot("de", "écris « dictionnaire de \"Ada\" vers 12, \"Bob\" vers 15 »")
            paires = []
            while True:
                k = self.addition()
                self.attendre_mot("vers", "chaque élément s'écrit « clé vers valeur »")
                v = self.addition()
                paires.append((k, v))
                if not self.prendre_sym(","):
                    break
            kt, vt = paires[0][0].t, paires[0][1].t
            if kt not in (ENT, TXT):
                self.err("les clés d'un dictionnaire doivent être des entiers ou des textes")
            for k, v in paires:
                if est_num(v.t) and est_num(vt) and v.t != vt:
                    vt = DEC
            dt = ("dico", kt, vt)
            code = f"{self.c.ctype(dt)}()" + "".join(
                f".mettre({self.c.conv(k, kt, self.L, 'la clé')}, {self.c.conv(v, vt, self.L)})" for k, v in paires)
            return R(code, dt)
        if w in ("cles", "valeurs") and w1 == "de":
            self.i += 2
            d = self.argument()
            if not est_dico(d.t):
                self.err(f"« {w} de » s'applique à un dictionnaire")
            return R(f"{d.code}.{'cles' if w == 'cles' else 'vals'}", ("liste", d.t[1] if w == "cles" else d.t[2]))
        if w == "message" and w1 == "de" and self.m(2) == "erreur":
            if not self.c.erreurs:
                self.err("« message d'erreur » n'existe que dans le bloc « sinon » d'un « essayer »")
            self.i += 3
            return R(f"{self.c.erreurs[-1]}.message", TXT)
        if w == "ligne" and w1 == "de" and self.m(2) == "erreur" and self.c.erreurs:
            self.i += 3
            return R(f"((ent){self.c.erreurs[-1]}.ligne)", ENT)
        # construction d'objet
        if w in ("nouveau", "nouvelle") and w1 in self.c.types:
            ti = self.c.types[w1]
            self.i += 2
            if self.s() == "(":
                return self.constructeur(ti)
            aff = []
            if self.prendre_mot("avec"):
                while True:
                    c = self.m()
                    if c not in ti.champs:
                        self.err(f"le type {ti.affiche} n'a pas de champ « {self.pk().raw if self.pk() else ''} »")
                    self.i += 1
                    if not (self.prendre_sym("=") or self.prendre_mot("vaut", "valant", "egal")):
                        self.err(f"écris « nouveau {ti.affiche} avec {c} = ... »")
                    self.prendre_mot("a")
                    v = self.addition()
                    aff.append(f"_o.c_{c} = {self.c.conv(v, ti.champs[c], self.L, f'le champ « {c} »')};")
                    if not self.prendre_sym(","):
                        break
            if not aff:
                return R(f"T_{ti.nom}()", ("type", ti.nom))
            return R(f"([&]() {{ T_{ti.nom} _o; {' '.join(aff)} return _o; }}())", ("type", ti.nom))
        if w in self.c.types and self.s(1) == "(":
            self.i += 1
            return self.constructeur(self.c.types[w])
        # fonctions intégrées à deux mots / un mot
        cle = DEUX_MOTS.get((w, w1))
        if cle and (self.m(2) == "de" or cle in ("taille",)):
            self.i += 2
            self.prendre_mot("de")
            return self.integree(cle, self.argument())
        if w == "element" or w == "caractere":
            self.i += 1
            idx = self.argument()
            self.attendre_mot("de", f"écris « {w} 2 de notes »")
            src = self.argument()
            return self.indexer(src, idx)
        if w == "morceau" and w1 == "de":
            self.i += 2
            src = self.argument()
            self.attendre_mot("de", "écris « morceau de t de 2 à 5 »")
            a = self.argument()
            self.attendre_mot("a", "écris « morceau de t de 2 à 5 »")
            b = self.argument()
            if src.t != TXT or a.t != ENT or b.t != ENT:
                self.err("« morceau de TEXTE de N à M »")
            return R(f"pa_morceau({src.code}, {a.code}, {b.code}, {n})", TXT)
        if w == "position" and w1 == "de" and trouver(self.T, {"dans"}, self.i) is not None:
            self.i += 2
            x = self.argument()
            self.attendre_mot("dans", "écris « position de 5 dans notes »")
            src = self.argument()
            if src.t == TXT:
                return R(f"pa_position_texte({src.code}, {self.c.conv(x, TXT, self.L)})", ENT)
            if est_liste(src.t):
                return R(f"{src.code}.position({self.c.conv(x, src.t[1], self.L)})", ENT)
            self.err("« position de X dans » une liste ou un texte")
        if w == "decouper":
            self.i += 1
            src = self.argument()
            self.attendre_mot("par", "écris « découper t par \",\" »")
            sep = self.argument()
            if src.t != TXT or sep.t != TXT:
                self.err("« découper TEXTE par TEXTE »")
            return R(f"pa_decouper({src.code}, {sep.code})", ("liste", TXT))
        if w == "lignes" and w1 == "de":
            self.i += 2
            src = self.argument()
            return R(f"pa_decouper({self.c.conv(src, TXT, self.L)}, Texte(\"\\n\"))", ("liste", TXT))
        if w == "joindre":
            self.i += 1
            src = self.argument()
            self.attendre_mot("avec", "écris « joindre mots avec \", \" »")
            sep = self.argument()
            if src.t != ("liste", TXT) or sep.t != TXT:
                self.err("« joindre LISTE_DE_TEXTES avec TEXTE »")
            return R(f"pa_joindre({src.code}, {sep.code})", TXT)
        if w == "remplacer":
            self.i += 1
            a = self.argument()
            self.attendre_mot("par", "écris « remplacer \"a\" par \"b\" dans t »")
            b = self.argument()
            self.attendre_mot("dans", "écris « remplacer \"a\" par \"b\" dans t »")
            src = self.argument()
            return R(f"pa_remplacer({self.c.conv(src, TXT, self.L)}, {self.c.conv(a, TXT, self.L)}, {self.c.conv(b, TXT, self.L)})", TXT)
        if w in FONCS_UN and w1 == "de" and w not in self.c.fonctions and w not in self.c.tous_champs:
            self.i += 2
            return self.integree(w, self.argument())
        # fonctions, champs, variables
        return self.nom()

    def constructeur(self, ti):
        self.i += 1
        if self.prendre_sym(")"):
            vals = []
        else:
            vals = self.liste_valeurs(")")
        if len(vals) != len(ti.ordre):
            self.err(f"{ti.affiche}(...) attend {len(ti.ordre)} valeur(s) : {', '.join(ti.ordre)}")
        args = ", ".join(self.c.conv(v, ti.champs[c], self.L, f"le champ « {c} »") for v, c in zip(vals, ti.ordre))
        return R(f"pa_nouveau_{ti.nom}({args})", ("type", ti.nom))

    def integree(self, f, a):
        n = self.L.num
        f = FONCS_UN.get(f, f)
        if f in ("racine", "sin", "cos", "tan", "log", "exp", "atan", "asin", "acos"):
            if not est_num(a.t):
                self.err(f"cette fonction demande un nombre, pas un {self.c.nom_t(a.t)}")
            x = self.c.conv(a, DEC, self.L)
            if f == "racine":
                return R(f"pa_racine({x}, {n})", DEC)
            if f == "log":
                return R(f"pa_log({x}, {n})", DEC)
            return R(f"{f}({x})", DEC)
        if f in ("carre", "cube"):
            if not est_num(a.t):
                self.err("carré/cube demande un nombre")
            return R(f"({a.code} * {a.code}" + (f" * {a.code})" if f == "cube" else ")"), a.t)
        if f == "absolu":
            if not est_num(a.t):
                self.err("valeur absolue demande un nombre")
            return R(f"pa_abs_{'e' if a.t == ENT else 'd'}({a.code})", a.t)
        if f in ("arrondi", "partie"):
            if not est_num(a.t):
                self.err("arrondi / partie entière demande un nombre")
            fn = "pa_arrondi" if f == "arrondi" else "pa_partie_entiere"
            return R(f"{fn}({self.c.conv(a, DEC, self.L)})", ENT)
        if f == "fact":
            self.num1(a, ENT, "factorielle")
            return R(f"pa_fact({a.code}, {n})", ENT)
        if f in ("maj", "min"):
            if a.t != TXT:
                self.err("majuscules/minuscules s'applique à un texte")
            return R(f"pa_casse({a.code}, {'true' if f == 'maj' else 'false'})", TXT)
        if f == "nettoyer":
            return R(f"pa_nettoyer({self.c.conv(a, TXT, self.L)})", TXT)
        if f == "entexte":
            return R(self.c.en_texte(a), TXT)
        if f == "taille":
            if a.t == TXT:
                return R(f"pa_taille_texte({a.code})", ENT)
            if est_liste(a.t):
                return R(f"((ent){a.code}.n)", ENT)
            if est_dico(a.t):
                return R(f"((ent){a.code}.cles.n)", ENT)
            self.err("« taille de » s'applique à un texte, une liste ou un dictionnaire")
        if f in ("somme", "moyenne", "minimum", "maximum", "premier", "dernier"):
            if not est_liste(a.t):
                self.err(f"« {f} de » s'applique à une liste")
            e = a.t[1]
            if f == "premier":
                return R(f"{a.code}.at(1, {n})", e)
            if f == "dernier":
                return R(f"{a.code}.at({a.code}.n, {n})", e)
            if f in ("somme", "moyenne") and not est_num(e):
                self.err(f"« {f} » demande une liste de nombres")
            if f in ("minimum", "maximum") and not (est_num(e) or e == TXT):
                self.err(f"« {f} » demande une liste de nombres ou de textes")
            if f == "somme":
                return R(f"pa_somme({a.code})", e)
            if f == "moyenne":
                return R(f"pa_moyenne({a.code}, {n})", DEC)
            return R(f"pa_{f}({a.code}, {n})", e)
        self.err(f"fonction inconnue « {f} »")

    def nom(self):
        t = self.T[self.i]
        if t.k != "mot":
            self.err(f"« {t.raw} » inattendu")
        w = t.v
        c = self.c
        p = c.portee
        # méthode de l'objet courant
        if p.type_ and w in p.type_.methodes and c.variable(w) is None:
            self.i += 1
            f = p.type_.methodes[w]
            return R(f"m_{w}({self.args(f)})", f.ret, appel=True)
        # fonction
        if w in c.fonctions and c.variable(w) is None:
            self.i += 1
            f = c.fonctions[w]
            return R(f"f_{w}({self.args(f)})", f.ret, appel=True)
        # champ / méthode « x de p »
        if self.m(1) == "de" and (w in c.tous_champs or w in c.toutes_methodes) and (c.variable(w) is None or w in c.tous_champs):
            self.i += 2
            obj = self.argument()
            return self.membre(obj, w)
        v = c.variable(w)
        if v is not None:
            self.i += 1
            return v
        if self.m(1) == "de":                       # « z de p » : p est-il un objet ?
            sauve = self.i
            self.i += 2
            try:
                obj = self.argument()
            except ErreurParle:
                obj = None
            if obj is not None and est_struct(obj.t):
                return self.membre(obj, w)
            self.i = sauve
        c.inconnu(w, t, self.L)


# ============================================================================
#  Compilateur : vérification + génération C++
# ============================================================================
class Portee:
    def __init__(self, globale, fonction=None, type_=None, isr=False, fichier=None):
        self.globale = globale
        self.fichier = fichier    # chaque fichier (programme ou module) a ses propres variables globales
        self.fonction = fonction
        self.type_ = type_
        self.isr = isr
        self.locaux = {}      # nom -> type
        self.params = {}


class Compilateur:
    MOTS_RESERVES = {"si", "sinon", "fin", "alors", "et", "ou", "non", "de", "a", "dans", "pour", "tant", "que",
                     "repeter", "fois", "vrai", "faux", "est", "plus", "moins", "ecrire", "fonction", "type",
                     "retourner", "broche", "liste", "nouveau", "avec", "entier", "decimal", "texte", "booleen",
                     "haut", "bas", "en", "par", "sur", "chaque", "pas", "vaut", "lire"}

    def __init__(self, cible="pc", fichier="programme.parle"):
        self.cible = cible
        self.fichier = fichier
        self.types = {}
        self.fonctions = {}
        self.globales = {}      # nom C++ -> type
        self.glob_index = {}    # (fichier, nom) -> nom C++
        self.constantes = set() # noms C++
        self.volatiles = set()
        self.includes = []
        self.cpp_global = []
        self.isrs = []          # (nom, broche, front, lignes)
        self.taches = []        # (période ms code, lignes)
        self.boucle = None      # lignes de loop()
        self.serie = None
        self.cpt = 0
        self.portee = Portee(True, fichier=fichier)
        self.boucle_prof = 0
        self.erreurs = []       # noms des erreurs rattrapées (blocs « essayer » imbriqués)

    # ---------------- types
    def lit(self, n):
        if self.cible == "carte":
            return f"{n}L"
        return f"{n}LL"

    def ctype(self, t):
        if t == ENT:
            return "ent"
        if t == DEC:
            return "dec"
        if t == TXT:
            return "Texte"
        if t == BOOL:
            return "bool"
        if t == RIEN:
            return "void"
        if est_liste(t):
            return f"Liste<{self.ctype(t[1])} >"
        if est_dico(t):
            return f"Dico<{self.ctype(t[1])}, {self.ctype(t[2])} >"
        if est_struct(t):
            return f"T_{t[1]}"
        raise ValueError(t)

    def nom_t(self, t):
        if t in (ENT, TXT, BOOL):
            return t
        if t == DEC:
            return "décimal"
        if t == RIEN:
            return "rien (la fonction ne renvoie rien)"
        if est_liste(t):
            return f"liste de {self.nom_t(t[1])}s"
        if est_dico(t):
            return f"dictionnaire de {self.nom_t(t[1])}s vers {self.nom_t(t[2])}s"
        if est_struct(t):
            return self.types[t[1]].affiche
        return str(t)

    def defaut(self, t):
        return {ENT: "0", DEC: "0.0", BOOL: "false"}.get(t, f"{self.ctype(t)}()")

    def type_depuis(self, T, L):
        if mot(T, 0) in ("dictionnaire", "dictionnaires"):
            reste = T[1 + (mot(T, 1) == "de"):]
            k = trouver(reste, {"vers"})
            if k is None or k == 0 or k == len(reste) - 1:
                L.err("écris « dictionnaire de textes vers entiers »")
            cle = self.type_depuis(reste[:k], L)
            if cle not in (ENT, TXT):
                L.err("les clés d'un dictionnaire doivent être des entiers ou des textes")
            return ("dico", cle, self.type_depuis(reste[k + 1:], L))
        T = [t for t in T if not (t.k == "mot" and t.v in ("de", "type"))] if T and mot(T, 0) not in ("liste", "listes") else T
        if not T:
            L.err("il manque le type : entier, décimal, texte, booléen, liste de ..., ou un type que tu as créé")
        w = mot(T, 0)
        if w in ("liste", "listes"):
            reste = T[1:]
            if mot(reste, 0) == "de":
                reste = reste[1:]
            if not reste:
                L.err("liste de quoi ? ex : « liste de entiers »")
            return ("liste", self.type_depuis(reste, L))
        if len(T) > 1:
            L.err(f"type incompréhensible : « {' '.join(t.raw for t in T)} »")
        if w in TYPES_BASE:
            return TYPES_BASE[w]
        if w == "nombre":
            return DEC
        if w in self.types:
            return ("type", w)
        if w and w.endswith("s") and w[:-1] in self.types:
            return ("type", w[:-1])
        sug = difflib.get_close_matches(w or "", list(TYPES_BASE) + list(self.types), 1)
        L.err(f"type inconnu « {T[0].raw} »" + (f" (tu voulais dire « {sug[0]} » ?)" if sug else
              " — types possibles : entier, décimal, texte, booléen, liste de ..."))

    def conv(self, r, t, L, quoi="la valeur"):
        if r.t == t:
            return r.code
        if r.t == ENT and t == DEC:
            return f"((dec){r.code})"
        if r.t == ("liste", ENT) and t == ("liste", DEC):
            return f"pa_en_liste_dec({r.code})"
        if r.t == RIEN:
            L.err(f"{quoi} : cette fonction ne renvoie rien")
        conseil = ""
        if r.t == DEC and t == ENT:
            conseil = " (utilise « arrondi de ... » ou « partie entière de ... »)"
        elif t == TXT:
            conseil = " (ajoute « en texte » après la valeur)"
        elif r.t == TXT and est_num(t):
            conseil = " (ajoute « en entier » ou « en décimal » après le texte)"
        L.err(f"{quoi} doit être un {self.nom_t(t)}, mais c'est un {self.nom_t(r.t)}{conseil}")

    def en_texte(self, r):
        if r.t == TXT:
            return r.code
        if r.t == RIEN:
            raise ErreurParle(0, "valeur vide")
        return f"vers_texte({r.code})"

    def assembler(self, parts, L):
        morceaux = []
        for genre, v in parts:
            if genre == "texte":
                morceaux.append(f"Texte({chaine_cpp(v)})")
            else:
                r = self.expr(v, L)
                if r.t == RIEN:
                    L.err("cette fonction ne renvoie rien, on ne peut pas l'écrire")
                morceaux.append(self.en_texte(r))
        if not morceaux:
            return 'Texte("")'
        return " + ".join(morceaux) if len(morceaux) > 1 else morceaux[0]

    # ---------------- variables
    def connue(self, w):
        return self.variable(w) is not None

    def variable(self, w):
        p = self.portee
        if w in p.locaux:
            return R(f"v_{w}", p.locaux[w], lv=True)
        if w in p.params:
            return R(f"v_{w}", p.params[w], lv=True)
        if p.type_ and w in p.type_.champs:
            return R(f"c_{w}", p.type_.champs[w], lv=True)
        cn = self.glob_index.get((p.fichier, w))
        if cn is not None:
            return R(cn, self.globales[cn], lv=cn not in self.constantes)
        return None

    def inconnu(self, w, t, L):
        noms = set(self.portee.locaux) | set(self.portee.params) | set(self.fonctions) | \
            {nm for (f, nm) in self.glob_index if f == self.portee.fichier}
        sug = difflib.get_close_matches(w, list(noms), 1)
        msg = f"« {t.raw} » n'existe pas"
        if sug:
            msg += f" — tu voulais dire « {sug[0]} » ?"
        else:
            msg += " (pour écrire du texte : « écrire : Bonjour » ou mets-le entre guillemets)"
        L.err(msg)

    def creer(self, nom, t, L):
        if nom in self.MOTS_RESERVES:
            L.err(f"« {nom} » est un mot du langage, choisis un autre nom")
        if nom in self.fonctions or nom in self.types:
            L.err(f"« {nom} » est déjà le nom d'une fonction ou d'un type")
        if t == RIEN:
            L.err("cette fonction ne renvoie rien : impossible de ranger son résultat")
        p = self.portee
        if p.globale:
            if p.fichier == self.fichier:
                cn = f"v_{nom}"
            else:
                cn = "v_" + re.sub(r"\W", "_", os.path.splitext(os.path.basename(p.fichier))[0]) + f"__{nom}"
            self.globales[cn] = t
            self.glob_index[(p.fichier, nom)] = cn
            return R(cn, t, lv=True)
        p.locaux[nom] = t
        return R(f"v_{nom}", t, lv=True)

    @property
    def tous_champs(self):
        return {c for ti in self.types.values() for c in ti.champs}

    @property
    def toutes_methodes(self):
        return {m for ti in self.types.values() for m in ti.methodes}

    def expr(self, T, L):
        return Expr(self, T, L).tout()

    def cond(self, T, L):
        r = self.expr(T, L)
        if r.t != BOOL:
            L.err(f"une condition doit être vraie ou fausse, ici c'est un {self.nom_t(r.t)} "
                  "(ex : « si x est supérieur à 3 »)")
        return r.code

    def cible_lv(self, T, L, t_val=None):
        """Partie gauche d'une affectation. Crée la variable si besoin."""
        if not T:
            L.err("il manque le nom de la variable")
        if len(T) == 1 and T[0].k == "mot":
            v = self.variable(T[0].v)
            if v is None:
                if t_val is None:
                    L.err(f"la variable « {T[0].raw} » n'existe pas encore")
                return self.creer(T[0].v, t_val, L), True
            w = T[0].v
            if v.code in self.constantes and w not in self.portee.locaux and w not in self.portee.params:
                L.err(f"« {T[0].raw} » est une constante, on ne peut pas la changer")
            if self.portee.isr and v.code in self.globales:
                self.volatiles.add(v.code)
            return v, False
        r = self.expr(T, L)
        if not r.lv:
            L.err("on ne peut pas ranger une valeur ici (il faut une variable, un champ ou un élément de liste)")
        if r.ecriture:
            r = R(r.ecriture, r.t, lv=True)
        return r, False

    def lire_broche(self, b, L):
        code = self.code_broche(b, L)
        if self.cible == "carte":
            if b.k == "mot" and re.fullmatch(r"[Aa]\d+", b.raw) and not self.connue(b.v):
                return f"((ent)analogRead({code}))"
            return f"((ent)digitalRead({code}))"
        return f"pa_lire_broche({code})"

    def code_broche(self, b, L):
        if b.k == "nb":
            return b.v if self.cible == "carte" else f'Texte("{b.v}")'
        v = self.variable(b.v)
        if v is not None:
            if v.t != ENT:
                L.err("un numéro de broche doit être un entier")
            return v.code if self.cible == "carte" else f"vers_texte({v.code})"
        if b.v == "led":
            return "LED_BUILTIN" if self.cible == "carte" else 'Texte("LED")'
        if not re.fullmatch(r"[A-Za-z]\w*", b.raw):
            L.err(f"nom de broche invalide « {b.raw} »")
        return b.raw if self.cible == "carte" else f'Texte("{b.raw}")'

    def pc_seulement(self, L, quoi):
        if self.cible == "carte":
            L.err(f"{quoi} n'existent pas sur une carte (seulement sur PC)")

    # ---------------- passe 1 : déclarations
    def declarer(self, prog):
        for n in prog:
            if n.k == "type":
                if n.nom in self.types:
                    n.L.err(f"le type « {n.nom_affiche} » existe déjà")
                self.types[n.nom] = InfoType(n.nom, n.nom_affiche, n)
        for ti in self.types.values():
            for (c, tt, dv, C) in ti.node.champs:
                if c in ti.champs:
                    C.err(f"champ « {c} » en double")
                ti.champs[c] = self.type_depuis(tt, C)
                ti.ordre.append(c)
                ti.defauts[c] = (dv, C)
            for f in ti.node.methodes:
                ti.methodes[f.nom] = self.signature(f, ti)
        for n in prog:
            if n.k == "fonction":
                if n.nom in self.fonctions:
                    n.L.err(f"la fonction « {n.nom} » existe déjà")
                if n.nom in self.types:
                    n.L.err(f"« {n.nom} » est déjà un type")
                self.fonctions[n.nom] = self.signature(n, None)

    def signature(self, n, ti):
        params = []
        for p, tt in n.params:
            if p in self.MOTS_RESERVES:
                n.L.err(f"« {p} » est un mot du langage, choisis un autre nom de paramètre")
            params.append((p, self.type_depuis(tt, n.L)))
        ret = self.type_depuis(n.ret, n.L) if n.ret else RIEN
        return InfoFonction(n.nom, params, ret, n, ti)

    # ---------------- instructions
    def bloc(self, corps, ind):
        out = []
        for n in corps:
            if self.portee.globale:
                self.portee.fichier = n.L.fichier
            out += self.instr(n, ind)
        return out

    def instr(self, n, ind):
        pad = "  " * ind
        L = n.L
        k = n.k
        num = L.num
        if k in ("fonction", "type"):
            if not self.portee.globale or ind != 1:
                L.err("une fonction ou un type se déclare en dehors des autres blocs")
            return []
        if k == "inclure":
            self.includes.append(n.nom)
            return []
        if k == "cpp":
            if n.glob:
                self.cpp_global += n.lignes
                return []
            return [pad + "// code C++ direct"] + [pad + l.strip() for l in n.lignes]
        if k == "ecrire":
            return [pad + f"pa_ecrire({self.assembler_parts(n.parts, L)}, {'true' if n.nl else 'false'});"]
        if k == "assigner":
            val = self.expr(n.val, L)
            cible, nouveau = self.cible_lv(n.cible, L, val.t)
            return [pad + f"{cible.code} = {self.conv(val, cible.t, L, 'la valeur rangée')};"]
        if k == "decl":
            if n.const:
                val = self.expr(n.val, L)
                if self.variable(n.nom) is not None:
                    L.err(f"« {n.nom} » existe déjà")
                if not self.portee.globale:
                    L.err("une constante se déclare en dehors des fonctions")
                r = self.creer(n.nom, val.t, L)
                self.constantes.add(r.code)
                return [pad + f"{r.code} = {val.code};"]
            t = self.type_depuis(n.type, L)
            if self.variable(n.nom) is not None and (n.nom in self.portee.locaux or self.portee.globale):
                existant = self.variable(n.nom)
                if existant.t != t:
                    L.err(f"« {n.nom} » existe déjà comme {self.nom_t(existant.t)}")
            else:
                self.creer(n.nom, t, L)
            code = self.variable(n.nom).code
            if n.val:
                val = self.expr(n.val, L)
                return [pad + f"{code} = {self.conv(val, t, L)};"]
            return [pad + f"{code} = {self.defaut(t)};"]
        if k == "demander":
            t = n.type
            existant = self.variable(n.cible[0].v) if len(n.cible) == 1 and n.cible[0].k == "mot" else None
            if t is None:
                if existant is None and len(n.cible) == 1:
                    L.err(f"précise le type : « demander un entier dans {n.cible[0].raw} » "
                          "(entier, décimal, texte ou booléen)")
                t = existant.t if existant else self.expr(n.cible, L).t
            if t not in (ENT, DEC, TXT, BOOL):
                L.err("on ne peut demander qu'un entier, un décimal, un texte ou un booléen")
            q = f"Texte({chaine_cpp(decoder_echappements(n.question.v))})" if n.question else \
                f"Texte({chaine_cpp(n.cible[-1].raw + ' ? ')})"
            cible, _ = self.cible_lv(n.cible, L, t)
            if cible.t != t:
                L.err(f"« {n.cible[0].raw} » est un {self.nom_t(cible.t)}")
            f = {ENT: "entier", DEC: "decimal", TXT: "texte", BOOL: "booleen"}[t]
            return [pad + f"{cible.code} = pa_demander_{f}({q}, {num});"]
        if k == "si":
            out = []
            for j, (c, corps) in enumerate(n.branches):
                code = self.cond(c, L)
                out.append(pad + ("if (" if j == 0 else "} else if (") + code + ") {")
                out += self.bloc(corps, ind + 1)
            if n.sinon:
                out.append(pad + "} else {")
                out += self.bloc(n.sinon, ind + 1)
            out.append(pad + "}")
            return out
        if k == "tantque":
            out = [pad + f"while ({self.cond(n.cond, L)}) {{"]
            out += self.dans_boucle(n.corps, ind + 1)
            return out + [pad + "}"]
        if k == "toujours":
            out = [pad + "while (true) {"]
            out += self.dans_boucle(n.corps, ind + 1)
            return out + [pad + "  PA_CEDER();", pad + "}"]
        if k == "repeter":
            r = self.expr(n.n, L)
            if r.t != ENT:
                L.err("le nombre de répétitions doit être un entier")
            self.cpt += 1
            i = f"_r{self.cpt}"
            out = [pad + f"for (ent {i} = 0, {i}n = {r.code}; {i} < {i}n; {i}++) {{"]
            out += self.dans_boucle(n.corps, ind + 1)
            return out + [pad + "}"]
        if k == "pour":
            a, b = self.expr(n.a, L), self.expr(n.b, L)
            pas = self.expr(n.pas, L) if n.pas else R(self.lit(1), ENT)
            for x in (a, b, pas):
                if not est_num(x.t):
                    L.err("« pour i de A à B » demande des nombres")
            t = DEC if DEC in (a.t, b.t, pas.t) else ENT
            var, _ = self.cible_lv([Tok("mot", n.var, 0, n.var)], L, t)
            if var.t != t:
                L.err(f"« {n.var} » est déjà un {self.nom_t(var.t)}")
            self.cpt += 1
            c = self.cpt
            ct = self.ctype(t)
            out = [pad + "{",
                   pad + f"  {ct} _fin{c} = {self.conv(b, t, L)}, _pas{c} = {self.conv(pas, t, L)};",
                   pad + f"  if (_pas{c} == 0) pa_fatal({num}, \"le pas de la boucle « pour » vaut zéro\");",
                   pad + f"  for ({var.code} = {self.conv(a, t, L)}; _pas{c} > 0 ? {var.code} <= _fin{c} : {var.code} >= _fin{c}; {var.code} += _pas{c}) {{"]
            out += self.dans_boucle(n.corps, ind + 2)
            return out + [pad + "  }", pad + "}"]
        if k == "pourchaque":
            src = self.expr(n.src, L)
            if src.t == TXT:
                src = R(f"pa_decouper({src.code}, Texte(\"\"))", ("liste", TXT))
            if est_dico(src.t):
                src = R(f"{src.code}.cles", ("liste", src.t[1]))
            if not est_liste(src.t):
                L.err("« pour chaque » parcourt une liste ou un texte")
            var, _ = self.cible_lv([Tok("mot", n.var, 0, n.var)], L, src.t[1])
            if var.t != src.t[1]:
                L.err(f"« {n.var} » est déjà un {self.nom_t(var.t)}")
            self.cpt += 1
            c = self.cpt
            out = [pad + "{", pad + f"  {self.ctype(src.t)} _l{c} = {src.code};",
                   pad + f"  for (int _k{c} = 0; _k{c} < _l{c}.n; _k{c}++) {{",
                   pad + f"    {var.code} = _l{c}.d[_k{c}];"]
            out += self.dans_boucle(n.corps, ind + 2)
            return out + [pad + "  }", pad + "}"]
        if k in ("sortir", "continuer"):
            if self.boucle_prof == 0:
                L.err(f"« {L.texte} » en dehors d'une boucle")
            return [pad + ("break;" if k == "sortir" else "continue;")]
        if k == "stop":
            return [pad + "pa_arret(0);"]
        if k == "essayer":
            if self.cible == "carte":
                L.err("« essayer » n'est pas disponible sur carte (pas d'exceptions sur microcontrôleur) : "
                      "vérifie les valeurs avec « si » avant de les utiliser")
            self.cpt += 1
            e = f"_err{self.cpt}"
            out = [pad + "try {"] + self.bloc(n.corps, ind + 1) + [pad + f"}} catch (const PaErreur& {e}) {{"]
            self.erreurs.append(e)
            out += self.bloc(n.secours, ind + 1)
            self.erreurs.pop()
            return out + [pad + "}"]
        if k == "retour":
            f = self.portee.fonction
            if f is None:
                L.err("« retourner » ne s'utilise que dans une fonction")
            if n.val is None:
                if f.ret != RIEN:
                    L.err(f"la fonction « {f.nom} » doit renvoyer un {self.nom_t(f.ret)}")
                return [pad + "return;"]
            if f.ret == RIEN:
                L.err(f"la fonction « {f.nom} » ne renvoie rien (ajoute « renvoie TYPE » après ses paramètres)")
            r = self.expr(n.val, L)
            return [pad + f"return {self.conv(r, f.ret, L, 'la valeur renvoyée')};"]
        if k == "erreur":
            r = self.expr(n.val, L)
            return [pad + f"pa_fatal({num}, {self.en_texte(r)}.c());"]
        if k == "verifier":
            c = self.cond(n.cond, L)
            msg = f"{self.en_texte(self.expr(n.msg, L))}.c()" if n.msg else chaine_cpp('vérification échouée : ' + L.texte)
            return [pad + f"if (!{c}) pa_fatal({num}, {msg});"]
        if k == "appel":
            if not n.expr:
                L.err("phrase vide")
            r = self.expr(n.expr, L)
            if not r.appel:
                w = n.expr[0]
                if w.k == "mot" and not self.connue(w.v) and w.v not in self.fonctions:
                    self.inconnu(w.v, w, L)
                L.err("je ne comprends pas cette phrase (ce n'est ni une action ni un appel de fonction)")
            return [pad + r.code + ";"]
        if k == "ajouter":
            val = self.expr(n.val, L)
            cible, _ = self.cible_lv(n.cible, L)
            if est_liste(cible.t):
                return [pad + f"{cible.code}.ajouter({self.conv(val, cible.t[1], L, 'l’élément ajouté')});"]
            if est_num(cible.t):
                return [pad + f"{cible.code} += {self.conv(val, cible.t, L)};"]
            if cible.t == TXT:
                return [pad + f"{cible.code} = {cible.code} + {self.en_texte(val)};"]
            L.err(f"on ne peut pas ajouter à un {self.nom_t(cible.t)}")
        if k == "retirer":
            val = self.expr(n.val, L)
            cible, _ = self.cible_lv(n.cible, L)
            if est_liste(cible.t):
                return [pad + f"{cible.code}.retirer_valeur({self.conv(val, cible.t[1], L)}, {num});"]
            if est_dico(cible.t):
                return [pad + f"{cible.code}.retirer({self.conv(val, cible.t[1], L, 'la clé')}, {num});"]
            if est_num(cible.t):
                return [pad + f"{cible.code} -= {self.conv(val, cible.t, L)};"]
            L.err(f"on ne peut pas retirer d'un {self.nom_t(cible.t)}")
        if k == "retirer_elem":
            cible, _ = self.cible_lv(n.cible, L)
            if not est_liste(cible.t):
                L.err("« retirer élément N de » s'applique à une liste")
            return [pad + f"{cible.code}.retirer({self.conv(self.expr(n.idx, L), ENT, L)}, {num});"]
        if k == "inserer":
            cible, _ = self.cible_lv(n.cible, L)
            if not est_liste(cible.t):
                L.err("« insérer » s'applique à une liste")
            v = self.conv(self.expr(n.val, L), cible.t[1], L)
            p = self.conv(self.expr(n.pos, L), ENT, L)
            return [pad + f"{cible.code}.inserer({p}, {v}, {num});"]
        if k in ("vider", "inverser"):
            cible, _ = self.cible_lv(n.cible, L)
            if k == "vider" and est_dico(cible.t):
                return [pad + f"{cible.code}.vider();"]
            if not est_liste(cible.t):
                L.err(f"« {k} » s'applique à une liste")
            return [pad + f"{cible.code}.{k}();"]
        if k == "trier":
            cible, _ = self.cible_lv(n.cible, L)
            if not est_liste(cible.t):
                L.err("« trier » s'applique à une liste")
            e = cible.t[1]
            if n.champ:
                if not est_struct(e) or n.champ not in self.types[e[1]].champs:
                    L.err(f"les éléments n'ont pas de champ « {n.champ} »")
                ct = self.ctype(e)
                out = [pad + f"{cible.code}.trier_par([](const {ct}& a, const {ct}& b) {{ return a.c_{n.champ} < b.c_{n.champ}; }});"]
            else:
                if not (est_num(e) or e == TXT):
                    L.err("pour trier des objets, précise le champ : « trier robots par vitesse »")
                out = [pad + f"{cible.code}.trier();"]
            if n.decroissant:
                out.append(pad + f"{cible.code}.inverser();")
            return out
        if k == "modifier":
            cible, _ = self.cible_lv(n.cible, L)
            if not est_num(cible.t):
                L.err(f"on ne peut faire ce calcul que sur un nombre, « {L.texte} » vise un {self.nom_t(cible.t)}")
            val = self.expr(n.val, L) if n.val else R(self.lit(1), ENT)
            if n.op == "/":
                if cible.t == ENT:
                    L.err("diviser un entier : utilise un décimal, ou « x = x divisé entièrement par 2 »")
                return [pad + f"{cible.code} = pa_div({cible.code}, {self.conv(val, DEC, L)}, {num});"]
            return [pad + f"{cible.code} {n.op}= {self.conv(val, cible.t, L)};"]
        if k == "fichier_ecrire":
            self.pc_seulement(L, "les fichiers")
            val = self.expr(n.val, L)
            nom = self.expr(n.nom, L)
            return [pad + f"pa_ecrire_fichier({self.conv(nom, TXT, L, 'le nom du fichier')}, {self.en_texte(val)}, {'true' if n.ajout else 'false'}, {num});"]
        # --- matériel
        if k == "mode":
            b = self.code_broche(n.broche, L)
            if self.cible == "carte":
                return [pad + f"pinMode({b}, {n.mode});"]
            return [pad + f'pa_mode({b}, "{n.mode}");']
        if k == "ecrire_broche":
            b = self.code_broche(n.broche, L)
            if isinstance(n.val, str):
                v, numerique = ("1" if n.val == "haut" else "0"), True
            else:
                r = self.expr(n.val, L)
                if r.t == BOOL:
                    v, numerique = f"({r.code} ? 1 : 0)", True
                else:
                    v = self.conv(r, ENT, L, "la valeur écrite sur la broche")
                    numerique = len(n.val) == 1 and n.val[0].v in ("haut", "bas", "allume", "eteint")
            if self.cible == "carte":
                return [pad + (f"digitalWrite({b}, {'HIGH' if v == '1' else 'LOW' if v == '0' else v});" if numerique else f"analogWrite({b}, {v});")]
            return [pad + (f"pa_ecrire_num({b}, {v});" if numerique else f"pa_pwm({b}, {v});")]
        if k == "basculer":
            b = self.code_broche(n.broche, L)
            if self.cible == "carte":
                return [pad + f"digitalWrite({b}, !digitalRead({b}));"]
            return [pad + f"pa_basculer({b});"]
        if k == "attendre":
            r = self.expr(n.val, L)
            if not est_num(r.t):
                L.err("la durée doit être un nombre")
            if n.facteur < 1:
                return [pad + f"pa_attendre_us({self.conv(r, DEC, L)});"]
            mult = "" if n.facteur == 1 else f" * {n.facteur}"
            return [pad + f"pa_attendre_ms({self.conv(r, DEC, L)}{mult});"]
        if k == "son":
            b = self.code_broche(n.broche, L)
            f = self.conv(self.expr(n.freq, L), ENT, L, "la fréquence")
            d = "0"
            if n.duree:
                dr = self.expr(n.duree[0], L)
                if not est_num(dr.t):
                    L.err("la durée doit être un nombre")
                d = f"(ent)({dr.code} * {n.duree[1]})"
            if self.cible == "carte":
                return [pad + (f"tone({b}, {f}, {d});" if n.duree else f"tone({b}, {f});")]
            return [pad + f"pa_son({b}, {f}, {d});"]
        if k == "silence":
            b = self.code_broche(n.broche, L)
            return [pad + (f"noTone({b});" if self.cible == "carte" else f"pa_silence({b});")]
        if k == "serie":
            if not self.portee.globale or ind != 1:
                L.err("« port série à 115200 bauds » se met au début du programme")
            r = self.expr(n.val, L)
            self.serie = self.conv(r, ENT, L)
            return []
        if k == "interruption":
            if not self.portee.globale or ind != 1:
                L.err("« quand broche ... » se déclare au niveau principal du programme")
            self.cpt += 1
            nom = f"pa_interruption_{self.cpt}"
            ancien = self.portee
            self.portee = Portee(True, isr=True, fichier=L.fichier)
            corps = self.bloc(n.corps, 1)
            self.portee = ancien
            b = self.code_broche(n.broche, L)
            self.isrs.append((nom, b, n.front, corps, n.broche.raw))
            if self.cible == "carte":
                return [pad + f"attachInterrupt(digitalPinToInterrupt({b}), {nom}, {n.front});"]
            return [pad + f"pa_ecrire(Texte(\"  [carte] interruption sur broche {n.broche.raw} ({n.front}) : jamais déclenchée en simulation PC\"), true);"]
        if k == "tache":
            if not self.portee.globale or ind != 1:
                L.err("« toutes les ... » se déclare au niveau principal du programme")
            r = self.expr(n.val, L)
            if not est_num(r.t):
                L.err("la période doit être un nombre")
            corps = self.bloc(n.corps, 2)
            self.taches.append((f"({r.code}) * {n.facteur}", corps))
            return []
        L.err(f"instruction non gérée : {k}")

    def assembler_parts(self, parts, L):
        if not parts:
            return 'Texte("")'
        morceaux = []
        for j, (genre, v) in enumerate(parts):
            morceaux.append((genre, v))
        # les valeurs séparées par des virgules sont séparées par un espace
        code = []
        for j, (genre, v) in enumerate(morceaux):
            if genre == "texte":
                code.append(f"Texte({chaine_cpp(v)})")
            else:
                r = self.expr(v, L)
                if r.t == RIEN:
                    L.err("cette fonction ne renvoie rien, on ne peut pas l'écrire")
                code.append(self.en_texte(r))
        if all(g == "expr" for g, _ in morceaux) and len(morceaux) > 1:
            return ' + Texte(" ") + '.join(code)
        return " + ".join(code) if len(code) > 1 else code[0]

    def dans_boucle(self, corps, ind):
        self.boucle_prof += 1
        try:
            return self.bloc(corps, ind)
        finally:
            self.boucle_prof -= 1

    # ---------------- fonctions
    def compiler_fonction(self, f, ti=None):
        ancien = self.portee
        self.portee = Portee(False, fonction=f, type_=ti, fichier=f.node.L.fichier)
        for p, t in f.params:
            self.portee.params[p] = t
        corps = self.bloc(f.node.corps, 1)
        locaux = self.portee.locaux
        self.portee = ancien
        decl = [f"  {self.ctype(t)} v_{nm} = {self.defaut(t)};" for nm, t in locaux.items()]
        fin = []
        if f.ret != RIEN:
            fin = [f"  pa_fatal({f.node.L.num}, \"la fonction {f.nom} s'est terminée sans « retourner »\");",
                   f"  return {self.defaut(f.ret)};"]
        return decl + corps + fin

    def sig_cpp(self, f, prefixe=""):
        params = ", ".join(f"{self.ctype(t)} v_{p}" for p, t in f.params)
        nom = f"m_{f.nom}" if f.type_ else f"f_{f.nom}"
        return f"{self.ctype(f.ret)} {prefixe}{nom}({params})"

    # ---------------- programme complet
    def compiler(self, prog):
        self.declarer(prog)
        # corps principal
        principal = [n for n in prog if n.k not in ("fonction", "type")]
        dernier = None
        for n in principal:
            if n.k not in ("inclure", "cpp", "interruption", "tache", "serie"):
                dernier = n
        if dernier is not None and dernier.k == "toujours":
            principal.remove(dernier)
        setup = self.bloc(principal, 1)
        if dernier is not None and dernier.k == "toujours":
            self.boucle_prof += 1
            self.boucle = self.bloc(dernier.corps, 1)
            self.boucle_prof -= 1
        # valeurs par défaut des champs
        defauts = {}
        for ti in self.types.values():
            for c in ti.ordre:
                dv, C = ti.defauts[c]
                defauts[(ti.nom, c)] = self.conv(self.expr(dv, C), ti.champs[c], C) if dv else self.defaut(ti.champs[c])
        # fonctions et méthodes
        corps_f = {nm: self.compiler_fonction(f) for nm, f in self.fonctions.items()}
        corps_m = {(ti.nom, nm): self.compiler_fonction(f, ti) for ti in self.types.values() for nm, f in ti.methodes.items()}
        return self.emettre(setup, defauts, corps_f, corps_m)

    def ordre_types(self):
        vus, ordre = {}, []

        def visite(nom, chemin):
            if vus.get(nom) == 2:
                return
            if vus.get(nom) == 1:
                self.types[nom].node.L.err(f"le type « {self.types[nom].affiche} » se contient lui-même (directement ou via une liste)")
            vus[nom] = 1
            for t in self.types[nom].champs.values():
                while est_liste(t) or est_dico(t):
                    t = t[-1]
                if est_struct(t):
                    visite(t[1], chemin + [nom])
            vus[nom] = 2
            ordre.append(nom)
        for nom in self.types:
            visite(nom, [])
        return ordre

    def emettre(self, setup, defauts, corps_f, corps_m):
        o = []
        o.append(f"// Programme généré par PARLE {VERSION} depuis {os.path.basename(self.fichier)}")
        o.append(f"// Cible : {'carte (Arduino / ESP32 / STM32)' if self.cible == 'carte' else 'PC'}")
        if getattr(self, "langue", "fr") == "en":
            o.append("#define PA_ANGLAIS 1   // programme écrit en anglais : true / false")
        with open(os.path.join(ICI, "runtime.hpp"), encoding="utf-8") as f:
            o.append(f.read())
        for inc in self.includes:
            o.append(f"#include <{inc}>")
        if self.cpp_global:
            o.append("// ---- code C++ global")
            o += self.cpp_global
        # types
        if self.types:
            o.append("\n// ================= Types")
            for nom in self.types:
                o.append(f"struct T_{nom};")
            for nom in self.ordre_types():
                ti = self.types[nom]
                o.append(f"struct T_{nom} {{")
                for c in ti.ordre:
                    o.append(f"  {self.ctype(ti.champs[c])} c_{c};")
                init = ", ".join(f"c_{c}({defauts[(nom, c)]})" for c in ti.ordre)
                o.append(f"  T_{nom}()" + (f" : {init}" if init else "") + " {}")
                for f in ti.methodes.values():
                    o.append(f"  {self.sig_cpp(f)};")
                o.append("};")
            for nom in self.types:
                ti = self.types[nom]
                eq = " && ".join(f"a.c_{c} == b.c_{c}" for c in ti.ordre) or "true"
                o.append(f"static bool operator==(const T_{nom}& a, const T_{nom}& b) {{ return {eq}; }}")
                o.append(f"static bool operator!=(const T_{nom}& a, const T_{nom}& b) {{ return !(a == b); }}")
                o.append(f"static Texte vers_texte(const T_{nom}& o);")
            for nom in self.types:
                ti = self.types[nom]
                parts = ' + Texte(", ") + '.join(f'Texte("{c} : ") + vers_texte(o.c_{c})' for c in ti.ordre)
                o.append(f"static Texte vers_texte(const T_{nom}& o) {{ return Texte(\"{ti.affiche}(\")"
                         + (f" + {parts}" if parts else "") + " + Texte(\")\"); }")
                params = ", ".join(f"{self.ctype(ti.champs[c])} a_{c}" for c in ti.ordre)
                aff = " ".join(f"o.c_{c} = a_{c};" for c in ti.ordre)
                o.append(f"static T_{nom} pa_nouveau_{nom}({params}) {{ T_{nom} o; {aff} return o; }}")
        # variables globales
        if self.globales:
            o.append("\n// ================= Variables globales")
            for cn, t in self.globales.items():
                vol = "volatile " if cn in self.volatiles and t in (ENT, DEC, BOOL) else ""
                o.append(f"static {vol}{self.ctype(t)} {cn} = {self.defaut(t)};")
        # fonctions
        if self.fonctions:
            o.append("\n// ================= Fonctions")
            for f in self.fonctions.values():
                o.append(f"static {self.sig_cpp(f)};")
            for nm, f in self.fonctions.items():
                o.append(f"\nstatic {self.sig_cpp(f)} {{")
                o += corps_f[nm]
                o.append("}")
        for (tn, nm), lignes in corps_m.items():
            f = self.types[tn].methodes[nm]
            o.append(f"\n{self.sig_cpp(f, prefixe=f'T_{tn}::')} {{")
            o += lignes
            o.append("}")
        # interruptions
        for nom, b, front, corps, _ in self.isrs:
            o.append(f"\nstatic void {nom}() {{")
            o += corps
            o.append("}")
        # setup / loop
        carte = self.cible == "carte"
        o.append("\n// ================= Programme principal")
        o.append("void setup() {" if carte else "static void pa_setup() {")
        if carte:
            o.append(f"  Serial.begin({self.serie or 9600});")
            o.append("  delay(100);")
            o.append("  randomSeed(analogRead(0));")
        o += setup
        o.append("}")
        a_boucle = bool(self.boucle is not None or self.taches)
        o.append("\nvoid loop() {" if carte else "\nstatic void pa_loop() {")
        for j, (periode, corps) in enumerate(self.taches):
            o.append(f"  static ent _t{j} = pa_temps_ms();")
            o.append(f"  if (pa_temps_ms() - _t{j} >= (ent)({periode})) {{")
            o.append(f"    _t{j} += (ent)({periode});")
            o += corps
            o.append("  }")
        if self.boucle is not None:
            o += self.boucle
        elif self.taches and not carte:
            o.append("  pa_attendre_ms(1);")
        o.append("}")
        if not carte:
            o.append("\nint main() {")
            o.append("#ifdef _WIN32")
            o.append("  SetConsoleOutputCP(65001); SetConsoleCP(65001);   // accents dans la console Windows")
            o.append("#endif")
            o.append("  try {")
            o.append("    pa_setup();")
            if a_boucle:
                o.append("    for (;;) pa_loop();")
            o.append("  } catch (const PaErreur& e) {")
            o.append("    pa_signaler(e.ligne, e.message.c());")
            o.append("    return 1;")
            o.append("  }")
            o.append("  return 0;")
            o.append("}")
        return "\n".join(o) + "\n"


# ============================================================================
#  Ligne de commande
# ============================================================================
CARTES = {
    "uno": "arduino:avr:uno", "nano": "arduino:avr:nano", "mega": "arduino:avr:mega",
    "leonardo": "arduino:avr:leonardo", "esp32": "esp32:esp32:esp32",
    "esp8266": "esp8266:esp8266:nodemcuv2", "nucleo": "STMicroelectronics:stm32:Nucleo_64",
    "nucleo-f401re": "STMicroelectronics:stm32:Nucleo_64:pnum=NUCLEO_F401RE",
    "nucleo-l476rg": "STMicroelectronics:stm32:Nucleo_64:pnum=NUCLEO_L476RG",
    "bluepill": "STMicroelectronics:stm32:GenF1:pnum=BLUEPILL_F103C8",
    "blackpill": "STMicroelectronics:stm32:GenF4:pnum=BLACKPILL_F411CE",
    "pico": "rp2040:rp2040:rpipico",
}


def compiler_source(source, fichier, cible):
    analyseur = Analyseur(source, fichier)
    prog = analyseur.programme()
    comp = Compilateur(cible, fichier)
    comp.langue = analyseur.langue        # langue du programme principal : affichage de vrai / true
    return comp.compiler(prog)


def trouver_cxx():
    for c in ("g++", "clang++", "c++"):
        if shutil.which(c):
            return c
    return None


def dossier_cache():
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    d = os.path.join(base, "parle", VERSION)
    try:
        os.makedirs(d, exist_ok=True)
        return d
    except OSError:
        return None


def options_cxx():
    """Sous Windows, l'exécutable est autonome (-static) : il ne dépend pas des DLL C++
    trouvées dans le PATH (Git Bash en fournit d'autres versions, ce qui fait planter les erreurs)."""
    return ["-std=c++17", "-O2", "-w"] + (["-static"] if os.name == "nt" else [])


def compiler_natif(cpp, sortie):
    """Compile le C++ en exécutable. Un cache évite de recompiler un programme inchangé."""
    import hashlib
    cache = dossier_cache()
    cle = hashlib.sha256((" ".join(options_cxx()) + "\n" + cpp).encode("utf-8")).hexdigest()[:24]
    exe_cache = os.path.join(cache, cle + (".exe" if os.name == "nt" else "")) if cache else None
    if exe_cache and os.path.exists(exe_cache):
        shutil.copy2(exe_cache, sortie)
        return True
    if not compiler_natif_sans_cache(cpp, sortie):
        return False
    if exe_cache:
        try:
            shutil.copy2(sortie, exe_cache)
        except OSError:
            pass
    return True


def compiler_natif_sans_cache(cpp, sortie):
    cxx = trouver_cxx()
    if not cxx:
        print("✘ Aucun compilateur C++ trouvé. Installe g++ (Linux : sudo apt install g++, "
              "Windows : MinGW-w64 ou MSYS2, Mac : xcode-select --install).", file=sys.stderr)
        return False
    src = sortie + ".cpp"
    with open(src, "w", encoding="utf-8") as f:
        f.write(cpp)
    r = subprocess.run([cxx] + options_cxx() + [src, "-o", sortie], capture_output=True, text=True)
    if r.returncode != 0:
        print("✘ Le compilateur C++ a refusé le code généré (c'est un bug de PARLE ou du code C++ direct) :",
              file=sys.stderr)
        print(r.stderr[:4000], file=sys.stderr)
        return False
    return True


def ecrire_sketch(chemin, code, dossier=None):
    nom = re.sub(r"\W", "_", os.path.splitext(os.path.basename(chemin))[0])
    dossier = dossier or os.path.join(os.path.dirname(os.path.abspath(chemin)), nom)
    os.makedirs(dossier, exist_ok=True)
    ino = os.path.join(dossier, os.path.basename(dossier) + ".ino")
    with open(ino, "w", encoding="utf-8") as f:
        f.write(code)
    return dossier, ino


def main(argv=None):
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="parle", description=f"PARLE {VERSION} — programmer en français.")
    ap.add_argument("--version", action="version", version=f"PARLE {VERSION}")
    sous = ap.add_subparsers(dest="cmd")
    s = sous.add_parser("lancer", help="compiler et exécuter sur l'ordinateur")
    s.add_argument("fichier")
    s = sous.add_parser("compiler", help="créer un exécutable natif")
    s.add_argument("fichier")
    s.add_argument("-o", "--sortie")
    s = sous.add_parser("verifier", help="vérifier le programme (PC et carte)")
    s.add_argument("fichier")
    s = sous.add_parser("traduire", help="afficher le C++ généré")
    s.add_argument("fichier")
    s.add_argument("--cible", choices=["pc", "carte"], default="pc")
    s = sous.add_parser("carte", help="générer le sketch pour Arduino / ESP32 / STM32 (et téléverser)")
    s.add_argument("fichier")
    s.add_argument("--carte", help="uno, nano, mega, esp32, nucleo, bluepill, blackpill, pico... ou un FQBN")
    s.add_argument("--port", help="ex : /dev/ttyACM0 ou COM3")
    s.add_argument("-o", "--dossier")
    args = ap.parse_args(argv)
    if not args.cmd:
        ap.print_help()
        return 0
    try:
        with open(args.fichier, encoding="utf-8") as f:
            src = f.read()
    except FileNotFoundError:
        print(f"✘ Fichier introuvable : {args.fichier}", file=sys.stderr)
        return 1
    try:
        if args.cmd == "traduire":
            sys.stdout.write(compiler_source(src, args.fichier, args.cible))
        elif args.cmd == "verifier":
            compiler_source(src, args.fichier, "pc")
            try:
                compiler_source(src, args.fichier, "carte")
                print("✔ Programme correct (PC et carte).")
            except ErreurParle as e:
                print(f"✔ Programme correct pour PC.\n  (pas pour une carte : {e.msg})")
        elif args.cmd in ("lancer", "compiler"):
            cpp = compiler_source(src, args.fichier, "pc")
            if args.cmd == "compiler":
                sortie = args.sortie or (os.path.splitext(args.fichier)[0] + (".exe" if os.name == "nt" else ""))
                if not compiler_natif(cpp, sortie):
                    return 1
                print(f"✔ Exécutable créé : {sortie}")
                return 0
            with tempfile.TemporaryDirectory() as d:
                exe = os.path.join(d, "programme" + (".exe" if os.name == "nt" else ""))
                if not compiler_natif(cpp, exe):
                    return 1
                try:
                    return subprocess.call([exe])
                except KeyboardInterrupt:
                    return 130
        elif args.cmd == "carte":
            cpp = compiler_source(src, args.fichier, "carte")
            dossier, ino = ecrire_sketch(args.fichier, cpp, args.dossier)
            print(f"✔ Sketch créé : {ino}")
            if not args.carte:
                print("  Ouvre-le dans l'IDE Arduino (avec le core STM32duino pour STM32) et téléverse,")
                print("  ou relance avec --carte uno|nano|mega|esp32|nucleo|bluepill... [--port COM3]")
                return 0
            if not shutil.which("arduino-cli"):
                print("✘ arduino-cli introuvable : https://arduino.github.io/arduino-cli/", file=sys.stderr)
                return 1
            fqbn = CARTES.get(args.carte.lower(), args.carte)
            cmd = ["arduino-cli", "compile", "--fqbn", fqbn, dossier]
            if args.port:
                cmd += ["--upload", "-p", args.port]
            print("→", " ".join(cmd))
            return subprocess.call(cmd)
    except ErreurParle as e:
        print(f"✘ {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
