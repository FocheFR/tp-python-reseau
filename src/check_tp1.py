#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent
SCAN_PY = DOSSIER / "scan.py"
RESULTATS_JSON = DOSSIER / "résultats_scan.json"
RAPPORT_JSON = DOSSIER / "rapport_autocontrole.json"


def charger_module_scan():
    spec = importlib.util.spec_from_file_location("scan", SCAN_PY)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    acquis: list[str] = []
    a_retravailler: list[str] = []

    if not SCAN_PY.exists():
        a_retravailler.append("Fichier scan.py présent")
    else:
        acquis.append("Fichier scan.py présent")
        source = SCAN_PY.read_text(encoding="utf-8")

        if "ipaddress" in source and "127.0.0.1" in source:
            acquis.append("Validation IPv4 / périmètre 127.0.0.1 avec ipaddress")
        else:
            a_retravailler.append("Validation IPv4 / périmètre 127.0.0.1 avec ipaddress")

        if 'if __name__ == "__main__":' in source:
            acquis.append("Point d'entrée protégé (if __name__ == '__main__')")
        else:
            a_retravailler.append("Point d'entrée protégé (if __name__ == '__main__')")

        try:
            mod = charger_module_scan()
        except Exception as err:
            mod = None
            a_retravailler.append(f"Import propre de scan.py ({err})")

        if mod and hasattr(mod, "scan_port"):
            try:
                r_ouvert = mod.scan_port("127.0.0.1", 8000)
                r_ferme = mod.scan_port("127.0.0.1", 8099)
                etat_o = str(r_ouvert.get("etat", r_ouvert) if isinstance(r_ouvert, dict) else r_ouvert).lower()
                etat_f = str(r_ferme.get("etat", r_ferme) if isinstance(r_ferme, dict) else r_ferme).lower()

                if "ouvert" in etat_o or "open" in etat_o:
                    acquis.append("Détection port ouvert (127.0.0.1:8000)")
                else:
                    a_retravailler.append("Détection port ouvert (127.0.0.1:8000) — serveur_labo.py actif ?")

                if any(mot in etat_f for mot in ("ferm", "closed", "indetermine")):
                    acquis.append("Détection port fermé (127.0.0.1:8099)")
                else:
                    a_retravailler.append("Détection port fermé (127.0.0.1:8099)")
            except Exception as err:
                a_retravailler.append(f"Exécution de scan_port ({err})")

            try:
                mod.scan_port("8.8.8.8", 80)
                a_retravailler.append("Blocage d'une cible hors 127.0.0.1 (8.8.8.8 autorisée à tort)")
            except ValueError:
                acquis.append("Blocage strict d'une cible hors 127.0.0.1")
            except Exception as err:
                a_retravailler.append(f"Blocage cible externe (exception inattendue : {err})")
        else:
            a_retravailler.append("Fonction scan_port(hote, port) définie dans scan.py")

    if RESULTATS_JSON.exists():
        try:
            data = json.loads(RESULTATS_JSON.read_text(encoding="utf-8"))
            if data:
                acquis.append("Export JSON valide (résultats_scan.json)")
            else:
                a_retravailler.append("Export JSON non vide (résultats_scan.json)")
        except json.JSONDecodeError:
            a_retravailler.append("Format JSON valide dans résultats_scan.json")
    else:
        a_retravailler.append("Export JSON généré (résultats_scan.json)")

    rapport = {
        "tp": "TP1 - Scan de ports et découverte locale",
        "note_contexte": "Auto-contrôle local recréé (script check_tp1.py absent du kit fourni).",
        "acquis": acquis,
        "a_retravailler": a_retravailler,
    }
    RAPPORT_JSON.write_text(json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=== AUTO-CONTRÔLE TP1 ===")
    print(f"Acquis ({len(acquis)}) :")
    for item in acquis:
        print(f"  [OK] {item}")
    print(f"\nÀ retravailler ({len(a_retravailler)}) :")
    for item in a_retravailler:
        print(f"  [KO] {item}")
    print(f"\nRapport écrit dans : {RAPPORT_JSON.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())