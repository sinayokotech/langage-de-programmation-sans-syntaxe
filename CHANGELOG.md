# Historique des versions

## 1.0.0
- Compilateur complet : analyse des phrases, vérification des types, génération de C++ portable.
- Cibles : PC (exécutable natif via g++ ou clang++) et cartes Arduino AVR, ESP32, ESP8266, STM32 et RP2040.
- Types : entier, décimal, texte, booléen, listes, dictionnaires, types personnalisés avec méthodes.
- Gestion des erreurs : `vérifier`, `erreur`, `essayer … sinon … fin` (PC).
- Électronique : broches, PWM, lecture analogique, son, interruptions, tâches périodiques, port série.
- Modules (`utiliser`) avec une variable globale par fichier, et bibliothèque standard :
  `maths`, `textes`, `listes`, `temps`, `electronique`.
- Bloc `code C++` pour accéder directement au matériel et aux bibliothèques Arduino.
- Cours en 12 leçons avec corrigés testés, référence du langage, grammaire formelle.
- Extension VS Code (coloration syntaxique).
- Cache de compilation : un programme inchangé démarre instantanément.
- Programmes en anglais : `language english` en 1re ligne. Même analyse, même code produit
  (vérifié par la suite de tests). Vocabulaire généré automatiquement dans `docs/english.md`.
- Windows : exécutables autonomes (`-static`), indépendants des DLL C++ présentes dans le PATH.
