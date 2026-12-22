# Extension VS Code pour PARLE

Elle apporte :
- la coloration syntaxique des fichiers `.parle` (mots-clés, textes avec `{ }`, nombres, électronique) ;
- l'indentation automatique des blocs `si … fin`, `pour … fin`… ;
- des raccourcis de saisie : tape `si`, `pour`, `fonction`, `type`, `essayer`, `clignoter`, `toutes`, puis Tab.

## Installer
- Depuis le fichier `parle-langage-1.0.0.vsix` : dans VS Code, ouvre `Extensions` → `…` → `Installer depuis un VSIX…`.
- Ou, pour développer l'extension : copie ce dossier dans `~/.vscode/extensions/parle-langage`, puis redémarre VS Code.

## Recréer le .vsix
```bash
npx @vscode/vsce package
```
