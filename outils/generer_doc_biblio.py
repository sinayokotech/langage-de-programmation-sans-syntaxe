#!/usr/bin/env python3
"""Génère docs/bibliotheque.md à partir des commentaires de parle/biblio/*.parle."""
import glob, os, re
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
def fmt(lignes):
    """Texte normal en paragraphe, lignes de code dans un bloc."""
    res, code = [], []
    for l in lignes:
        if re.search(r" = |\(|^si |^écrire|^utiliser", l):
            code.append(l)
        else:
            if code:
                res += ["```"] + code + ["```"]; code = []
            res.append(l)
    if code:
        res += ["```"] + code + ["```"]
    return res


out = ["# Bibliothèque standard PARLE", "",
       "Document généré automatiquement à partir de `parle/biblio/` (`python3 outils/generer_doc_biblio.py`).", "",
       "S'utilise avec `utiliser \"nom_du_module\"`.", ""]
for f in sorted(glob.glob(os.path.join(RACINE, "parle", "biblio", "*.parle"))):
    nom = os.path.basename(f)[:-6]
    out += [f"## Module `{nom}`", "", f"```", f'utiliser "{nom}"', "```", ""]
    commentaires, dans_type = [], None
    for ligne in open(f, encoding="utf-8"):
        brut = ligne.rstrip("\n")
        s = brut.strip()
        if s.startswith("#"):
            c = s.lstrip("#").strip()
            if c and not set(c) <= set("="):
                commentaires.append(c)
            continue
        m_type = re.match(r"type\s+(\w+)", s)
        m_fn = re.match(r"fonction\s+(.+)$", s)
        if m_type and not brut.startswith(" "):
            dans_type = m_type.group(1)
            out += [f"### Type `{dans_type}`", ""]
            out += fmt([c for c in commentaires if not c.startswith("Bibliothèque") and not c.startswith("utiliser \"")]) + [""]
            champs = []
        elif dans_type and brut.startswith("    ") and not brut.startswith("        ") and " est " in s and not s.startswith("fonction"):
            champs.append(f"- champ `{s}`")
        elif m_fn:
            if dans_type and brut.startswith("    "):
                if champs:
                    out += champs + [""]
                    champs = []
                out.append(f"- méthode `{m_fn.group(1)}`")
            else:
                if dans_type:
                    out.append("")
                dans_type = None
                desc = fmt([c for c in commentaires if not c.startswith("Bibliothèque") and not c.startswith("utiliser \"")])
                out.append(f"### `{m_fn.group(1)}`")
                out += ([""] + desc if desc else []) + [""]
        elif s == "fin" and not brut.startswith(" ") and dans_type:
            if champs:
                out += champs
            out.append("")
            dans_type = None
        if not s.startswith("#"):
            commentaires = []
    out.append("")
open(os.path.join(RACINE, "docs", "bibliotheque.md"), "w", encoding="utf-8").write("\n".join(out))
print("docs/bibliotheque.md généré")
