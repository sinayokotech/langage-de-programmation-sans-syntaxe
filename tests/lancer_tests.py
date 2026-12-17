#!/usr/bin/env python3
"""Lance tous les tests : tests/*.parle comparés à tests/*.attendu
(entrée clavier optionnelle dans tests/*.entree), et tests/erreurs/*.parle
dont la 1re ligne « # attendu : ... » donne le morceau de message d'erreur attendu."""
import glob, os, subprocess, sys, tempfile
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
        r = subprocess.run([sys.executable, "-m", "parle", "lancer", f], input=entree, capture_output=True, text=True, encoding="utf-8", cwd=d, env=ENV)
    if r.stdout == open(att, encoding="utf-8").read():
        ok += 1; print(f"  ok   {os.path.basename(f)}")
    else:
        ko += 1; print(f"  ÉCHEC {os.path.basename(f)}\n{r.stdout}\n{r.stderr}")
for f in sorted(glob.glob(os.path.join(ICI, "erreurs", "*.parle"))):
    attendu = open(f, encoding="utf-8").readline().split(":", 1)[1].strip()
    r = subprocess.run([sys.executable, "-m", "parle", "lancer", f], capture_output=True, text=True, encoding="utf-8", env=ENV)
    if r.returncode != 0 and attendu in r.stderr:
        ok += 1; print(f"  ok   erreurs/{os.path.basename(f)}")
    else:
        ko += 1; print(f"  ÉCHEC erreurs/{os.path.basename(f)} : attendu « {attendu} »\n{r.stderr}")
# tous les exemples et corrigés du cours doivent compiler
for f in sorted(glob.glob(os.path.join(ICI, "..", "exemples", "*.parle")) + glob.glob(os.path.join(ICI, "..", "cours", "solutions", "*.parle"))):
    r = subprocess.run([sys.executable, "-m", "parle", "verifier", f], capture_output=True, text=True, encoding="utf-8", env=ENV)
    nom = os.path.relpath(f, os.path.join(ICI, ".."))
    if r.returncode == 0:
        ok += 1; print(f"  ok   {nom}")
    else:
        ko += 1; print(f"  ÉCHEC {nom}\n{r.stdout}{r.stderr}")
print(f"\n{ok} réussis, {ko} échoués")
sys.exit(1 if ko else 0)
