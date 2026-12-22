# Leçon 8 — Textes et fichiers

## Textes
```
nom = "Ada"
écrire "Bonjour " plus nom
écrire taille de "été"                    # 3 (les accents comptent pour un caractère)
écrire majuscules de nom, minuscules de nom
écrire caractère 1 de nom                 # "A"
écrire morceau de "bonjour" de 1 à 3      # "bon"
écrire découper "a,b,c" par ","           # [a, b, c]
écrire joindre ["a", "b"] avec " - "
écrire remplacer "chat" par "chien" dans "le chat"
écrire nettoyer de "  espace  "
si "bonjour" contient "jour" alors ...
```

## Fichiers (sur PC)
```
écrire "première ligne\n" dans le fichier "journal.txt"        # crée ou remplace
ajouter "deuxième ligne\n" au fichier "journal.txt"
contenu = lire fichier "journal.txt"
pour chaque ligne dans lignes de contenu
    écrire ligne
fin
si fichier "config.txt" existe alors ...
```
`\n` signifie « retour à la ligne ».

## Exercice
Dans la phrase « un langage simple pour un monde simple », compte les mots qui apparaissent plusieurs fois (utilise un dictionnaire), puis affiche la phrase en majuscules.
→ [solution](solutions/08_mots.parle)
