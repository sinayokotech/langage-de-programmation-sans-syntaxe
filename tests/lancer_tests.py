#!/usr/bin/env python3
"""Lance tous les tests : tests/*.parle comparés à tests/*.attendu
(entrée clavier optionnelle dans tests/*.entree), et tests/erreurs/*.parle
dont la 1re ligne « # attendu : ... » donne le morceau de message d'erreur attendu."""
import glob, os, subprocess, sys, tempfile
LIMITE = 120  # secondes : un test bloqué compte comme un échec au lieu de tout figer


def executer(args, **kw):
    kw.setdefault("stdin", subprocess.DEVNULL)
    try:
        return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", env=ENV, timeout=LIMITE, **kw)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 99, "", f"bloqué : aucune réponse après {LIMITE} s")
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..")
ENV = dict(os.environ, PYTHONPATH=os.path.abspath(RACINE))
ok = ko = 0
for f in sorted(glob.glob(os.path.join(ICI, "*.parle"))):
    att = f[:-6] + ".attendu"
    if not os.path.exists(att):
        continue
    ent = f[:-6] + ".entree"
    entree = open(ent, encoding="utf-8").read() if os.path.exists(ent) else ""
    with tempfile.TemporaryDirectory() as d:
        kw = {"input": entree, "stdin": None} if entree else {}
        r = executer([sys.executable, "-m", "parle", "lancer", f], cwd=d, **kw)
    if r.stdout == open(att, encoding="utf-8").read():
        ok += 1; print(f"  ok   {os.path.basename(f)}")
    else:
        ko += 1; print(f"  ÉCHEC {os.path.basename(f)}\n{r.stdout}\n{r.stderr}")
for f in sorted(glob.glob(os.path.join(ICI, "erreurs", "*.parle"))):
    attendu = open(f, encoding="utf-8").readline().split(":", 1)[1].strip()
    r = executer([sys.executable, "-m", "parle", "lancer", f])
    if r.returncode != 0 and attendu in r.stderr:
        ok += 1; print(f"  ok   erreurs/{os.path.basename(f)}")
    else:
        ko += 1; print(f"  ÉCHEC erreurs/{os.path.basename(f)} : attendu « {attendu} »\n{r.stderr}")
# tous les exemples et corrigés du cours doivent compiler
for f in sorted(glob.glob(os.path.join(ICI, "..", "exemples", "*.parle")) + glob.glob(os.path.join(ICI, "..", "exemples", "english", "*.parle")) + glob.glob(os.path.join(ICI, "..", "cours", "solutions", "*.parle"))):
    r = executer([sys.executable, "-m", "parle", "verifier", f])
    nom = os.path.relpath(f, os.path.join(ICI, ".."))
    if r.returncode == 0:
        ok += 1; print(f"  ok   {nom}")
    else:
        ko += 1; print(f"  ÉCHEC {nom}\n{r.stdout}{r.stderr}")
# un programme écrit en anglais doit donner exactement le même C++ que sa version française
def cpp(chemin, cible):
    r = executer([sys.executable, "-m", "parle", "traduire", chemin, "--cible", cible])
    lignes = (r.stdout + r.stderr).splitlines()[1:]                 # 1re ligne : nom du fichier
    return [l for l in lignes if not l.lstrip()[:1].isdigit()       # sans la ligne source citée
            and not l.startswith("#define PA_ANGLAIS")]                 # seul écart voulu : true / false


for f in sorted(glob.glob(os.path.join(ICI, "anglais", "*.parle"))):
    fr = os.path.join(ICI, "..", "exemples", os.path.basename(f))
    with tempfile.TemporaryDirectory() as d:
        fr2 = os.path.join(d, os.path.basename(f))
        with open(fr2, "w", encoding="utf-8") as g:                  # même numérotation de lignes
            g.write("langue française\n" + open(fr, encoding="utf-8").read())
        egal = all(cpp(fr2, c) == cpp(f, c) for c in ("pc", "carte"))
    nom = "anglais/" + os.path.basename(f)
    if egal:
        ok += 1; print(f"  ok   {nom} (même C++ qu'en français)")
    else:
        ko += 1; print(f"  ÉCHEC {nom} : le C++ diffère de la version française")
print(f"\n{ok} réussis, {ko} échoués")
sys.exit(1 if ko else 0)
