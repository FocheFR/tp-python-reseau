# TP Python Réseau — Scan de ports TCP local (TP 1)

Travaux pratiques de scripting Python appliqué au réseau (compétences RNCP **C08** / **C06**).  
Ce dépôt regroupe les supports de cours, les scripts du **TP 1 (Scan de ports et découverte locale — cas Atelier Boréal)**, les résultats JSON générés et le compte rendu final.

> **Avertissement sécurité & périmètre**  
> Les scripts de ce dépôt sont conçus exclusivement pour un usage pédagogique en laboratoire local. Le scanner est strictement verrouillé sur l'adresse de bouclage **`127.0.0.1`** (`127.0.0.1/32`). Ne l'utilisez pas sur un réseau ou un système tiers sans autorisation explicite.

---

## Structure du dépôt

```text
tp-python-reseau/
├── doc/                                                  # Supports de cours, fiches pratiques et énoncé TP 1
├── src/
│   ├── scan.py                                           # Scanner TCP local (Base 1, Base 2, Avancé et Bonus)
│   ├── serveur_labo.py                                   # Simulateur local écoutant sur 127.0.0.1:8000-8002
│   ├── check_tp1.py                                      # Script d'auto-contrôle local des jalons du TP 1
│   ├── résultats_scan.json                               # Export JSON UTF-8 des résultats du scan
│   └── rapport_autocontrole.json                         # Rapport généré par check_tp1.py (7/7 acquis)
├── Compte rendu - TP1 Scan de ports et découverte locale.pdf
├── .gitignore
└── README.md
```

---

## Fonctionnalités du TP 1 (`src/scan.py`)

Toutes les étapes du TP ont été implémentées uniquement avec la **bibliothèque standard de Python** (aucune dépendance externe) :

- **Base 1 — Validation stricte :** contrôle des couples `(hôte, port)` via `ipaddress` (IPv4, `.is_loopback` et verrouillage sur `127.0.0.1`).
- **Base 2 — Scan TCP prudent :** test via `socket.create_connection(..., timeout=0.5)` dans un bloc `with`, un essai par port, sans parallélisme et avec gestion précise des exceptions (`ConnectionRefusedError`, `TimeoutError`, `OSError`).
- **Avancé — Structures & export :** indexation en mémoire par tuple immuable `(ip, port)`, mesure de latence avec `time.perf_counter()` et export JSON UTF-8 (`src/résultats_scan.json`).
- **Bonus — Plage `/32` & services :** parcours de `127.0.0.1/32` (`ipaddress.ip_network`) et association d'un service supposé par numéro de port.

*Note : les scripts `serveur_labo.py` et `check_tp1.py` n'étant pas inclus dans l'archive d'origine, des équivalents locaux ont été développés dans `src/` pour simuler les ports `8000–8002` et vérifier les jalons.*

---

## Prérequis & exécution

- **Python 3.10+** (Windows, Linux ou macOS)
- Aucune installation `pip` requise

### 1. Cloner le dépôt

```bash
git clone [https://github.com/FocheFR/tp-python-reseau.git](https://github.com/FocheFR/tp-python-reseau.git)
cd tp-python-reseau
```

### 2. Lancer le serveur local (Terminal 1)

```bash
# Windows
python src/serveur_labo.py

# Linux / macOS
python3 src/serveur_labo.py
```

Laissez ce terminal ouvert pendant les tests, puis arrêtez le serveur avec `Ctrl+C` une fois terminé.

### 3. Lancer le scan et l'auto-contrôle (Terminal 2)

```bash
# Exécuter le scanner TCP et générer src/résultats_scan.json
python src/scan.py

# Vérifier les jalons et générer src/rapport_autocontrole.json
python src/check_tp1.py
```

---

## Licence et crédits

- **Supports pédagogiques (`doc/`) :** créés par **Gwenal Le Berre — SkillForge-IT**, mis à disposition selon les termes de la licence **Creative Commons Attribution – Partage dans les mêmes conditions 4.0 International (CC BY-SA 4.0)**.
- **Scripts et compte rendu (`src/`, PDF) :** réalisés par **Valentin Parent** (`FocheFR`) et partagés sous la même licence **CC BY-SA 4.0**.
