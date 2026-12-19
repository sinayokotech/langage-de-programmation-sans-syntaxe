#!/usr/bin/env python3
"""Génère docs/english.md à partir de la table de parle/anglais.py (jamais à la main)."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, ".."))
from parle import anglais  # noqa: E402

ENTETE = '''# PARLE in English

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
'''

def main():
    lignes = [ENTETE]
    for en, fr in sorted(anglais.TABLE.items(), key=lambda kv: " ".join(kv[0])):
        lignes.append(f"| `{' '.join(en)}` | `{' '.join(fr)}` |\n")
    chemin = os.path.join(ICI, "..", "docs", "english.md")
    with open(chemin, "w", encoding="utf-8") as f:
        f.write("".join(lignes))
    print(f"✔ {os.path.relpath(chemin)} : {len(anglais.TABLE)} tournures")

main()
