// ======================================================================
//  Bibliothèque d'exécution PARLE (incluse dans chaque programme compilé)
//  Fonctionne sur PC (g++/clang++) et sur carte (Arduino AVR, ESP32,
//  ESP8266, STM32duino, RP2040...). Aucune dépendance à la STL côté carte.
// ======================================================================
#pragma GCC diagnostic ignored "-Wunused-function"
#include <stdlib.h>
#include <string.h>
#include <math.h>
#if defined(ARDUINO)
  #include <Arduino.h>
  #define PA_CARTE 1
  typedef long ent;
  #define PA_CEDER() yield()
#else
  #ifdef _WIN32
    #define WIN32_LEAN_AND_MEAN
    #define NOMINMAX
    #include <windows.h>
  #endif
  #include <stdio.h>
  #include <chrono>
  #include <thread>
  #include <random>
  typedef long long ent;
  #define PA_CEDER() ((void)0)
#endif
typedef double dec;

// ---------------------------------------------------------------- sorties
static void pa_sortie(const char* s) {
#ifdef PA_CARTE
  Serial.print(s);
#else
  fputs(s, stdout); fflush(stdout);
#endif
}
static void pa_sortie_err(const char* s) {
#ifdef PA_CARTE
  Serial.print(s);
#else
  fflush(stdout); fputs(s, stderr); fflush(stderr);
#endif
}
static void pa_itoa(ent v, char* out) {
  char b[24]; int i = 0; bool neg = v < 0;
  unsigned long long u = neg ? (unsigned long long)(-(v + 1)) + 1ULL : (unsigned long long)v;
  do { b[i++] = (char)('0' + (int)(u % 10ULL)); u /= 10ULL; } while (u);
  int k = 0; if (neg) out[k++] = '-';
  while (i) out[k++] = b[--i];
  out[k] = 0;
}
static void pa_arret(int code) {
#ifdef PA_CARTE
  (void)code; Serial.flush(); while (1) { delay(1000); }
#else
  fflush(stdout); exit(code);
#endif
}
static void pa_fatal(int ligne, const char* a, const char* b = "", const char* c = "", const char* d = "", const char* e = "");
static void pa_signaler(int ligne, const char* msg) {
  char n[24]; pa_itoa(ligne, n);
  pa_sortie_err("\nErreur pendant l'exécution, ligne "); pa_sortie_err(n); pa_sortie_err(" : ");
  pa_sortie_err(msg); pa_sortie_err("\n");
}

// ---------------------------------------------------------------- Texte
struct Texte {
  char* d; int n;
  void init(const char* s, int len) { n = len; d = (char*)malloc((size_t)len + 1); if (len) memcpy(d, s, (size_t)len); d[len] = 0; }
  Texte() { init("", 0); }
  Texte(const char* s) { init(s, (int)strlen(s)); }
  Texte(const char* s, int len) { init(s, len); }
  Texte(const Texte& o) { init(o.d, o.n); }
  Texte& operator=(const Texte& o) { if (this != &o) { char* old = d; init(o.d, o.n); free(old); } return *this; }
  ~Texte() { free(d); }
  const char* c() const { return d; }
};
static Texte operator+(const Texte& a, const Texte& b) {
  Texte r; free(r.d); r.n = a.n + b.n; r.d = (char*)malloc((size_t)r.n + 1);
  memcpy(r.d, a.d, (size_t)a.n); memcpy(r.d + a.n, b.d, (size_t)b.n); r.d[r.n] = 0; return r;
}
static bool operator==(const Texte& a, const Texte& b) { return a.n == b.n && memcmp(a.d, b.d, (size_t)a.n) == 0; }
static bool operator!=(const Texte& a, const Texte& b) { return !(a == b); }
static bool operator<(const Texte& a, const Texte& b) { return strcmp(a.d, b.d) < 0; }
static bool operator>(const Texte& a, const Texte& b) { return strcmp(a.d, b.d) > 0; }
static bool operator<=(const Texte& a, const Texte& b) { return strcmp(a.d, b.d) <= 0; }
static bool operator>=(const Texte& a, const Texte& b) { return strcmp(a.d, b.d) >= 0; }

// ---------------------------------------------------------------- erreurs
// Sur PC, une erreur est une exception C++ : « essayer ... sinon ... fin » peut la rattraper.
// Sur carte, elle est affichée sur le port série et le programme s'arrête.
#ifndef PA_CARTE
struct PaErreur { Texte message; int ligne; };
#endif
static void pa_fatal(int ligne, const char* a, const char* b, const char* c, const char* d, const char* e) {
  Texte m = Texte(a) + Texte(b) + Texte(c) + Texte(d) + Texte(e);
#ifdef PA_CARTE
  pa_signaler(ligne, m.c()); pa_arret(1);
#else
  throw PaErreur{m, ligne};
#endif
}

static void pa_ecrire(const Texte& t, bool retour) { pa_sortie(t.c()); if (retour) pa_sortie("\n"); }

// ---------------------------------------------------------------- Liste
static void pa_fatal_indice(int ligne, ent i, ent n) {
  char a[24], b[24]; pa_itoa(i, a); pa_itoa(n, b);
  pa_fatal(ligne, "l'élément ", a, " n'existe pas (taille : ", b, ")");
}
template <class T> struct Liste {
  T* d; int n, cap;
  Liste() : d(0), n(0), cap(0) {}
  Liste(const Liste& o) : d(0), n(0), cap(0) { reserver(o.n); for (int i = 0; i < o.n; i++) d[i] = o.d[i]; n = o.n; }
  Liste& operator=(const Liste& o) { if (this != &o) { Liste t(o); echanger(t); } return *this; }
  ~Liste() { delete[] d; }
  void echanger(Liste& o) { T* td = d; d = o.d; o.d = td; int t = n; n = o.n; o.n = t; t = cap; cap = o.cap; o.cap = t; }
  void reserver(int c) {
    if (c <= cap) return;
    int nc = cap ? cap * 2 : 4; while (nc < c) nc *= 2;
    T* nd = new T[nc]; for (int i = 0; i < n; i++) nd[i] = d[i];
    delete[] d; d = nd; cap = nc;
  }
  Liste& ajouter(const T& x) { T tmp = x; reserver(n + 1); d[n++] = tmp; return *this; }
  T& at(ent i, int l) { if (i < 1 || i > n) pa_fatal_indice(l, i, n); return d[i - 1]; }
  const T& at(ent i, int l) const { if (i < 1 || i > n) pa_fatal_indice(l, i, n); return d[i - 1]; }
  void inserer(ent pos, const T& x, int l) {
    if (pos < 1 || pos > n + 1) pa_fatal_indice(l, pos, n);
    T tmp = x; reserver(n + 1);
    for (int i = n; i > pos - 1; i--) d[i] = d[i - 1];
    d[pos - 1] = tmp; n++;
  }
  void retirer(ent pos, int l) {
    if (pos < 1 || pos > n) pa_fatal_indice(l, pos, n);
    for (int i = (int)pos - 1; i < n - 1; i++) d[i] = d[i + 1];
    n--; d[n] = T();
  }
  ent position(const T& x) const { for (int i = 0; i < n; i++) if (d[i] == x) return i + 1; return 0; }
  bool contient(const T& x) const { return position(x) != 0; }
  void retirer_valeur(const T& x, int l) { ent p = position(x); if (!p) pa_fatal(l, "la valeur à retirer n'est pas dans la liste"); retirer(p, l); }
  void vider() { delete[] d; d = 0; n = 0; cap = 0; }
  void inverser() { for (int i = 0, j = n - 1; i < j; i++, j--) { T t = d[i]; d[i] = d[j]; d[j] = t; } }
  template <class C> void trier_par(C avant) {          // tri de Shell, stable sur petites listes
    for (int g = n / 2; g > 0; g /= 2)
      for (int i = g; i < n; i++) { T t = d[i]; int j = i; while (j >= g && avant(t, d[j - g])) { d[j] = d[j - g]; j -= g; } d[j] = t; }
  }
  static bool pa_inf(const T& a, const T& b) { return a < b; }
  void trier() { trier_par(pa_inf); }
  ent taille() const { return n; }
};
template <class T> static Liste<T> operator+(const Liste<T>& a, const Liste<T>& b) { Liste<T> r(a); for (int i = 0; i < b.n; i++) r.ajouter(b.d[i]); return r; }
template <class T> static bool operator==(const Liste<T>& a, const Liste<T>& b) { if (a.n != b.n) return false; for (int i = 0; i < a.n; i++) if (!(a.d[i] == b.d[i])) return false; return true; }
template <class T> static bool operator!=(const Liste<T>& a, const Liste<T>& b) { return !(a == b); }

// ---------------------------------------------------------------- conversions en texte
static Texte vers_texte(const Texte& t) { return t; }
static Texte vers_texte(const char* s) { return Texte(s); }
#ifdef PA_ANGLAIS
static Texte vers_texte(bool b) { return Texte(b ? "true" : "false"); }
#else
static Texte vers_texte(bool b) { return Texte(b ? "vrai" : "faux"); }
#endif
static Texte vers_texte(ent v) { char b[24]; pa_itoa(v, b); return Texte(b); }
static Texte vers_texte(int v) { return vers_texte((ent)v); }
static Texte vers_texte(dec x) {
  if (x != x) return Texte("NaN");
  if (isinf(x)) return Texte(x > 0 ? "infini" : "-infini");
#ifdef PA_CARTE
  char buf[40]; int k = 0;
  if (x < 0) { buf[k++] = '-'; x = -x; }
  if (x >= 2e9) { char e[24]; int ex = 0; while (x >= 10) { x /= 10; ex++; } Texte m = vers_texte(x); pa_itoa(ex, e); return Texte(buf, k) + m + Texte("e") + Texte(e); }
  unsigned long ip = (unsigned long)x; unsigned long fr = (unsigned long)((x - (dec)ip) * 1000000.0 + 0.5);
  if (fr >= 1000000UL) { ip++; fr -= 1000000UL; }
  char t[16]; pa_itoa((ent)ip, t); for (int i = 0; t[i]; i++) buf[k++] = t[i];
  if (fr) { buf[k++] = '.'; char f[8]; for (int i = 5; i >= 0; i--) { f[i] = (char)('0' + fr % 10); fr /= 10; } int fin = 5; while (f[fin] == '0') fin--; for (int i = 0; i <= fin; i++) buf[k++] = f[i]; }
  buf[k] = 0; return Texte(buf);
#else
  char buf[48]; snprintf(buf, sizeof buf, "%.12g", x); return Texte(buf);
#endif
}
template <class K, class V> struct Dico;
template <class K, class V> static Texte vers_texte(const Dico<K, V>& d);
template <class T> static Texte vers_texte(const Liste<T>& l) {
  Texte r("[");
  for (int i = 0; i < l.n; i++) { if (i) r = r + Texte(", "); r = r + vers_texte(l.d[i]); }
  return r + Texte("]");
}

// ---------------------------------------------------------------- Dictionnaire
template <class K, class V> struct Dico {
  Liste<K> cles; Liste<V> vals;
  ent trouver(const K& k) const { return cles.position(k); }
  bool contient(const K& k) const { return trouver(k) != 0; }
  V& at(const K& k, int l) { ent p = trouver(k); if (!p) pa_fatal(l, "la clé ", vers_texte(k).c(), " n'existe pas dans le dictionnaire"); return vals.d[p - 1]; }
  const V& at(const K& k, int l) const { ent p = trouver(k); if (!p) pa_fatal(l, "la clé ", vers_texte(k).c(), " n'existe pas dans le dictionnaire"); return vals.d[p - 1]; }
  V& ref(const K& k) { ent p = trouver(k); if (!p) { cles.ajouter(k); vals.ajouter(V()); p = cles.n; } return vals.d[p - 1]; }
  Dico& mettre(const K& k, const V& v) { ref(k) = v; return *this; }
  void retirer(const K& k, int l) { ent p = trouver(k); if (!p) pa_fatal(l, "la clé ", vers_texte(k).c(), " n'existe pas dans le dictionnaire"); cles.retirer(p, l); vals.retirer(p, l); }
  void vider() { cles.vider(); vals.vider(); }
};
template <class K, class V> static bool operator==(const Dico<K, V>& a, const Dico<K, V>& b) {
  if (a.cles.n != b.cles.n) return false;
  for (int i = 0; i < a.cles.n; i++) { ent p = b.trouver(a.cles.d[i]); if (!p || !(b.vals.d[p - 1] == a.vals.d[i])) return false; }
  return true;
}
template <class K, class V> static bool operator!=(const Dico<K, V>& a, const Dico<K, V>& b) { return !(a == b); }
template <class K, class V> static Texte vers_texte(const Dico<K, V>& d) {
  Texte r("{");
  for (int i = 0; i < d.cles.n; i++) { if (i) r = r + Texte(", "); r = r + vers_texte(d.cles.d[i]) + Texte(" : ") + vers_texte(d.vals.d[i]); }
  return r + Texte("}");
}

// ---------------------------------------------------------------- lecture / conversions depuis texte
static bool pa_txt_ent(const Texte& t, ent* out) {
  const char* s = t.c(); while (*s == ' ') s++;
  bool neg = false; if (*s == '-' || *s == '+') { neg = (*s == '-'); s++; }
  if (!*s) return false;
  ent v = 0;
  while (*s >= '0' && *s <= '9') { v = v * 10 + (*s - '0'); s++; }
  while (*s == ' ') s++;
  if (*s) return false;
  *out = neg ? -v : v; return true;
}
static bool pa_txt_dec(const Texte& t, dec* out) {
  Texte c(t); for (int i = 0; i < c.n; i++) if (c.d[i] == ',') c.d[i] = '.';
  const char* s = c.c(); while (*s == ' ') s++; if (!*s) return false;
  char* fin; dec v = strtod(s, &fin); while (*fin == ' ') fin++;
  if (*fin) return false;
  *out = v; return true;
}
static ent pa_en_entier(const Texte& t, int l) { ent v; if (!pa_txt_ent(t, &v)) pa_fatal(l, "\"", t.c(), "\" n'est pas un nombre entier"); return v; }
static dec pa_en_decimal(const Texte& t, int l) { dec v; if (!pa_txt_dec(t, &v)) pa_fatal(l, "\"", t.c(), "\" n'est pas un nombre"); return v; }
static bool pa_en_booleen(const Texte& t, int l) {
  if (t == Texte("vrai") || t == Texte("oui") || t == Texte("1") || t == Texte("true") || t == Texte("yes")) return true;
  if (t == Texte("faux") || t == Texte("non") || t == Texte("0") || t == Texte("false") || t == Texte("no")) return false;
  pa_fatal(l, "\"", t.c(), "\" n'est ni vrai ni faux"); return false;
}

static Texte pa_lire_ligne(int l) {
#ifdef PA_CARTE
  (void)l; Texte r; char b[2] = {0, 0};
  while (true) {
    while (!Serial.available()) { delay(2); }
    int c = Serial.read(); if (c == '\n') break; if (c == '\r') continue;
    b[0] = (char)c; r = r + Texte(b);
  }
  pa_sortie(r.c()); pa_sortie("\n");
  return r;
#else
  int cap = 64, n = 0; char* b = (char*)malloc((size_t)cap); int c = 0;
  while ((c = fgetc(stdin)) != EOF && c != '\n') { if (c == '\r') continue; if (n + 1 >= cap) { cap *= 2; b = (char*)realloc(b, (size_t)cap); } b[n++] = (char)c; }
  if (c == EOF && n == 0) { free(b); pa_fatal(l, "plus rien à lire (fin de l'entrée)"); }
  Texte r(b, n); free(b); return r;
#endif
}
static Texte pa_demander_texte(const Texte& q, int l) { pa_sortie(q.c()); return pa_lire_ligne(l); }
static ent pa_demander_entier(const Texte& q, int l) {
  while (true) { pa_sortie(q.c()); Texte s = pa_lire_ligne(l); ent v; if (pa_txt_ent(s, &v)) return v; pa_sortie("Ce n'est pas un nombre entier, recommence.\n"); }
}
static dec pa_demander_decimal(const Texte& q, int l) {
  while (true) { pa_sortie(q.c()); Texte s = pa_lire_ligne(l); dec v; if (pa_txt_dec(s, &v)) return v; pa_sortie("Ce n'est pas un nombre, recommence.\n"); }
}
static bool pa_demander_booleen(const Texte& q, int l) {
  while (true) {
    pa_sortie(q.c()); Texte s = pa_lire_ligne(l);
    if (s == Texte("oui") || s == Texte("vrai") || s == Texte("o") || s == Texte("yes") || s == Texte("y") || s == Texte("true")) return true;
    if (s == Texte("non") || s == Texte("faux") || s == Texte("n") || s == Texte("no") || s == Texte("false")) return false;
    pa_sortie("Réponds par oui ou non (yes / no).\n");
  }
}

// ---------------------------------------------------------------- calcul
static ent pa_div_ent(ent a, ent b, int l) { if (b == 0) pa_fatal(l, "division par zéro"); return a / b; }
static ent pa_mod(ent a, ent b, int l) { if (b == 0) pa_fatal(l, "modulo par zéro"); return a % b; }
static dec pa_div(dec a, dec b, int l) { if (b == 0) pa_fatal(l, "division par zéro"); return a / b; }
static dec pa_racine(dec x, int l) { if (x < 0) pa_fatal(l, "racine carrée d'un nombre négatif"); return sqrt(x); }
static dec pa_log(dec x, int l) { if (x <= 0) pa_fatal(l, "logarithme d'un nombre négatif ou nul"); return log(x); }
static ent pa_puiss_ent(ent a, ent e, int l) { if (e < 0) pa_fatal(l, "puissance négative d'un entier (utilise un décimal)"); ent r = 1; while (e-- > 0) r *= a; return r; }
static ent pa_fact(ent n, int l) { if (n < 0) pa_fatal(l, "factorielle d'un nombre négatif"); ent r = 1; for (ent k = 2; k <= n; k++) r *= k; return r; }
static ent pa_abs_e(ent x) { return x < 0 ? -x : x; }
static dec pa_abs_d(dec x) { return x < 0 ? -x : x; }
static ent pa_arrondi(dec x) { return (ent)floor(x + 0.5); }
static ent pa_partie_entiere(dec x) { return (ent)floor(x); }
static ent pa_min_e(ent a, ent b) { return a < b ? a : b; }
static ent pa_max_e(ent a, ent b) { return a > b ? a : b; }
static dec pa_min_d(dec a, dec b) { return a < b ? a : b; }
static dec pa_max_d(dec a, dec b) { return a > b ? a : b; }
#ifndef PA_CARTE
static std::mt19937_64& pa_alea() { static std::mt19937_64 g((unsigned long long)std::random_device{}()); return g; }
static auto pa_debut = std::chrono::steady_clock::now();
#endif
static ent pa_hasard(ent a, ent b, int l) {
  if (b < a) pa_fatal(l, "hasard : la borne de fin est plus petite que celle du début");
#ifdef PA_CARTE
  return (ent)random((long)a, (long)b + 1);
#else
  return a + (ent)(pa_alea()() % (unsigned long long)(b - a + 1));
#endif
}
static ent pa_temps_ms() {
#ifdef PA_CARTE
  return (ent)millis();
#else
  return (ent)std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - pa_debut).count();
#endif
}
static void pa_attendre_ms(dec ms) {
  if (ms <= 0) return;
#ifdef PA_CARTE
  delay((unsigned long)ms);
#else
  std::this_thread::sleep_for(std::chrono::microseconds((long long)(ms * 1000)));
#endif
}
static void pa_attendre_us(dec us) {
  if (us <= 0) return;
#ifdef PA_CARTE
  delayMicroseconds((unsigned int)us);
#else
  std::this_thread::sleep_for(std::chrono::microseconds((long long)us));
#endif
}

// ---------------------------------------------------------------- listes : calculs
static Liste<dec> pa_en_liste_dec(const Liste<ent>& l) { Liste<dec> r; for (int i = 0; i < l.n; i++) r.ajouter((dec)l.d[i]); return r; }
template <class T> static T pa_somme(const Liste<T>& l) { T s = 0; for (int i = 0; i < l.n; i++) s += l.d[i]; return s; }
template <class T> static dec pa_moyenne(const Liste<T>& l, int li) { if (!l.n) pa_fatal(li, "moyenne d'une liste vide"); return (dec)pa_somme(l) / (dec)l.n; }
template <class T> static T pa_minimum(const Liste<T>& l, int li) { if (!l.n) pa_fatal(li, "minimum d'une liste vide"); T m = l.d[0]; for (int i = 1; i < l.n; i++) if (l.d[i] < m) m = l.d[i]; return m; }
template <class T> static T pa_maximum(const Liste<T>& l, int li) { if (!l.n) pa_fatal(li, "maximum d'une liste vide"); T m = l.d[0]; for (int i = 1; i < l.n; i++) if (m < l.d[i]) m = l.d[i]; return m; }

// ---------------------------------------------------------------- textes (UTF-8)
static ent pa_taille_texte(const Texte& t) { ent k = 0; for (int i = 0; i < t.n; i++) if (((unsigned char)t.d[i] & 0xC0) != 0x80) k++; return k; }
static int pa_octet_du_car(const Texte& t, ent idx) { ent k = 0; for (int i = 0; i < t.n; i++) if (((unsigned char)t.d[i] & 0xC0) != 0x80) { if (k == idx) return i; k++; } return t.n; }
static Texte pa_caractere(const Texte& t, ent i, int l) {
  ent n = pa_taille_texte(t); if (i < 1 || i > n) pa_fatal_indice(l, i, n);
  int a = pa_octet_du_car(t, i - 1), b = pa_octet_du_car(t, i); return Texte(t.d + a, b - a);
}
static Texte pa_morceau(const Texte& t, ent de, ent a, int l) {
  ent n = pa_taille_texte(t); if (de < 1 || a > n || de > a + 1) pa_fatal(l, "morceau de texte hors limites");
  int x = pa_octet_du_car(t, de - 1), y = pa_octet_du_car(t, a); return Texte(t.d + x, y - x);
}
static Texte pa_casse(const Texte& t, bool maj) {
  Texte r(t);
  for (int i = 0; i < r.n; i++) {
    unsigned char c = (unsigned char)r.d[i];
    if (maj && c >= 'a' && c <= 'z') r.d[i] = (char)(c - 32);
    else if (!maj && c >= 'A' && c <= 'Z') r.d[i] = (char)(c + 32);
    else if (c == 0xC3 && i + 1 < r.n) {                 // lettres accentuées latin-1
      unsigned char e = (unsigned char)r.d[i + 1];
      if (maj && e >= 0xA0 && e <= 0xBE && e != 0xB7) r.d[i + 1] = (char)(e - 0x20);
      else if (!maj && e >= 0x80 && e <= 0x9E && e != 0x97) r.d[i + 1] = (char)(e + 0x20);
      i++;
    }
  }
  return r;
}
static bool pa_contient_texte(const Texte& t, const Texte& s) { return strstr(t.c(), s.c()) != 0; }
static ent pa_position_texte(const Texte& t, const Texte& s) {
  const char* p = strstr(t.c(), s.c()); if (!p) return 0;
  return pa_taille_texte(Texte(t.c(), (int)(p - t.c()))) + 1;
}
static Liste<Texte> pa_decouper(const Texte& t, const Texte& sep) {
  Liste<Texte> r;
  if (sep.n == 0) { ent n = pa_taille_texte(t); for (ent i = 1; i <= n; i++) r.ajouter(pa_caractere(t, i, 0)); return r; }
  const char* s = t.c();
  while (true) { const char* p = strstr(s, sep.c()); if (!p) { r.ajouter(Texte(s)); break; } r.ajouter(Texte(s, (int)(p - s))); s = p + sep.n; }
  return r;
}
static Texte pa_joindre(const Liste<Texte>& l, const Texte& sep) { Texte r; for (int i = 0; i < l.n; i++) { if (i) r = r + sep; r = r + l.d[i]; } return r; }
static Texte pa_remplacer(const Texte& t, const Texte& a, const Texte& b) {
  if (a.n == 0) return t;
  return pa_joindre(pa_decouper(t, a), b);
}
static Texte pa_nettoyer(const Texte& t) {
  int a = 0, b = t.n; while (a < b && (t.d[a] == ' ' || t.d[a] == '\t' || t.d[a] == '\n' || t.d[a] == '\r')) a++;
  while (b > a && (t.d[b - 1] == ' ' || t.d[b - 1] == '\t' || t.d[b - 1] == '\n' || t.d[b - 1] == '\r')) b--;
  return Texte(t.d + a, b - a);
}

// ---------------------------------------------------------------- fichiers (PC)
#ifndef PA_CARTE
static Texte pa_lire_fichier(const Texte& nom, int l) {
  FILE* f = fopen(nom.c(), "rb"); if (!f) pa_fatal(l, "impossible d'ouvrir le fichier \"", nom.c(), "\"");
  fseek(f, 0, SEEK_END); long n = ftell(f); fseek(f, 0, SEEK_SET);
  char* b = (char*)malloc((size_t)n + 1); size_t lu = fread(b, 1, (size_t)n, f); fclose(f);
  Texte r(b, (int)lu); free(b); return r;
}
static void pa_ecrire_fichier(const Texte& nom, const Texte& contenu, bool ajout, int l) {
  FILE* f = fopen(nom.c(), ajout ? "ab" : "wb"); if (!f) pa_fatal(l, "impossible d'écrire dans le fichier \"", nom.c(), "\"");
  fwrite(contenu.c(), 1, (size_t)contenu.n, f); fclose(f);
}
static bool pa_fichier_existe(const Texte& nom) { FILE* f = fopen(nom.c(), "rb"); if (f) { fclose(f); return true; } return false; }
#endif

// ---------------------------------------------------------------- simulation des broches (PC)
#ifndef PA_CARTE
static Liste<Texte> pa_broches_noms; static Liste<ent> pa_broches_val;
static ent* pa_etat(const Texte& p) { ent i = pa_broches_noms.position(p); if (!i) { pa_broches_noms.ajouter(p); pa_broches_val.ajouter(0); i = pa_broches_noms.n; } return &pa_broches_val.d[i - 1]; }
static void pa_sim(const Texte& p, const char* msg, const Texte& v = Texte("")) { pa_sortie((Texte("  [carte] broche ") + p + Texte(" : ") + Texte(msg) + v + Texte("\n")).c()); }
static void pa_mode(const Texte& p, const char* m) { if (!strcmp(m, "INPUT_PULLUP")) *pa_etat(p) = 1; pa_sim(p, "mode ", Texte(m)); }
static void pa_ecrire_num(const Texte& p, ent v) { *pa_etat(p) = v ? 1 : 0; pa_sim(p, v ? "ALLUMÉE (haut)" : "éteinte (bas)"); }
static void pa_basculer(const Texte& p) { pa_ecrire_num(p, *pa_etat(p) ? 0 : 1); }
static void pa_pwm(const Texte& p, ent v) { *pa_etat(p) = v; pa_sim(p, "PWM ", vers_texte(v)); }
static ent pa_lire_broche(const Texte& p) {
  if ((p.d[0] == 'A' || p.d[0] == 'a') && p.d[1] >= '0' && p.d[1] <= '9') {   // capteur simulé : suite reproductible
    static unsigned long long g = 12345; g = g * 6364136223846793005ULL + 1442695040888963407ULL; return (ent)((g >> 33) % 1024);
  }
  return *pa_etat(p);
}
static void pa_son(const Texte& p, ent f, ent d) { pa_sim(p, "son ", vers_texte(f) + Texte(" Hz") + (d > 0 ? Texte(" pendant ") + vers_texte(d) + Texte(" ms") : Texte(""))); }
static void pa_silence(const Texte& p) { pa_sim(p, "silence"); }
#endif
// ====================================================================== fin du runtime
