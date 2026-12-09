#!/usr/bin/env python3
from __future__ import annotations

import ipaddress
import json
import socket
import time
from pathlib import Path

# Périmètre strict et paramètres de mesure
RESEAU_AUTORISE = "127.0.0.1/32"
PORTS_BORNES: tuple[int, ...] = (8000, 8001, 8002, 8003, 8099)
TIMEOUT_DEFAUT = 0.5
NB_ESSAIS = 1

# Table locale de services supposés (Partie 4 - Bonus)
SERVICES_SUPPOSES: dict[int, str] = {
    22: "ssh",
    80: "http",
    443: "https",
    8000: "http-alt / recette-1 (Atelier Boréal)",
    8001: "recette-2 (Atelier Boréal)",
    8002: "recette-3 (Atelier Boréal)",
}


def valider_cible(cible: tuple[str, int]) -> tuple[str, int]:
    """Valide un tuple (hôte, port) et impose strictement l'adresse IPv4 127.0.0.1."""
    hote, port = cible

    try:
        ip = ipaddress.ip_address(hote.strip())
    except ValueError as err:
        raise ValueError(f"Adresse IP invalide : {hote!r}") from err

    if ip.version != 4 or not ip.is_loopback or str(ip) != "127.0.0.1":
        raise ValueError(
            f"Cible hors périmètre autorisé : {ip} (seule 127.0.0.1 est permise)"
        )

    if not isinstance(port, int) or not (1 <= port <= 65535):
        raise ValueError(f"Port TCP invalide : {port}")

    return (str(ip), port)


def deviner_service(port: int) -> str:
    """Retourne un nom de service supposé à partir du numéro de port TCP."""
    if port in SERVICES_SUPPOSES:
        return SERVICES_SUPPOSES[port]
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        return "inconnu"


def scan_port(
    hote: str, port: int, timeout: float = TIMEOUT_DEFAUT
) -> dict[str, object]:
    """Teste l'ouverture d'un port TCP sur 127.0.0.1 avec timeout court."""
    ip_valide, port_valide = valider_cible((hote, port))
    debut = time.perf_counter()

    try:
        with socket.create_connection((ip_valide, port_valide), timeout=timeout):
            latence_ms = round((time.perf_counter() - debut) * 1000, 2)
            return {
                "hote": ip_valide,
                "port": port_valide,
                "etat": "ouvert",
                "service_suppose": deviner_service(port_valide),
                "latence_ms": latence_ms,
                "detail": "Connexion TCP établie (SYN -> SYN-ACK -> ACK)",
            }
    except ConnectionRefusedError:
        latence_ms = round((time.perf_counter() - debut) * 1000, 2)
        return {
            "hote": ip_valide,
            "port": port_valide,
            "etat": "ferme",
            "service_suppose": deviner_service(port_valide),
            "latence_ms": latence_ms,
            "detail": "Connexion refusée (RST) — aucun service en écoute ou accès refusé",
        }
    except TimeoutError:
        latence_ms = round((time.perf_counter() - debut) * 1000, 2)
        return {
            "hote": ip_valide,
            "port": port_valide,
            "etat": "indetermine",
            "service_suppose": deviner_service(port_valide),
            "latence_ms": latence_ms,
            "detail": (
                f"Délai expiré ({timeout}s) — impossible de distinguer fermé, "
                "filtré ou panne"
            ),
        }
    except OSError as err:
        latence_ms = round((time.perf_counter() - debut) * 1000, 2)
        return {
            "hote": ip_valide,
            "port": port_valide,
            "etat": "erreur",
            "service_suppose": deviner_service(port_valide),
            "latence_ms": latence_ms,
            "detail": f"Erreur socket/OS : {err}",
        }


def scanner_plage_locale(
    reseau_cidr: str,
    ports: tuple[int, ...] | list[int],
    timeout: float = TIMEOUT_DEFAUT,
) -> dict[tuple[str, int], dict[str, object]]:
    """Scanne exclusivement 127.0.0.1/32 et indexe les résultats par tuple (ip, port)."""
    reseau = ipaddress.ip_network(reseau_cidr, strict=True)
    if str(reseau) != RESEAU_AUTORISE:
        raise ValueError(
            f"Plage refusée ({reseau}) : périmètre strictement limité à {RESEAU_AUTORISE}."
        )

    # Le tuple (ip, port) est ordonné, immuable et hashable : idéal comme clé de dict
    resultats_par_tuple: dict[tuple[str, int], dict[str, object]] = {}
    for ip in reseau:
        cible = str(ip)
        for port in ports:
            cle: tuple[str, int] = (cible, port)
            resultats_par_tuple[cle] = scan_port(cible, port, timeout=timeout)

    return resultats_par_tuple


def exporter_json(
    resultats_par_tuple: dict[tuple[str, int], dict[str, object]],
    fichier_sortie: Path,
    timeout: float = TIMEOUT_DEFAUT,
) -> None:
    """Exporte les résultats en JSON UTF-8 (JSON impose des clés str, d'où la conversion)."""
    charge_utile = {
        "contexte": "Atelier Boréal - Recette locale",
        "perimetre": RESEAU_AUTORISE,
        "protocole": "TCP",
        "timeout_s": timeout,
        "essais_par_port": NB_ESSAIS,
        "resultats_par_cle_str": {
            f"{ip}:{port}": infos
            for (ip, port), infos in resultats_par_tuple.items()
        },
        "resultats": list(resultats_par_tuple.values()),
    }
    with fichier_sortie.open("w", encoding="utf-8") as f:
        json.dump(charge_utile, f, ensure_ascii=False, indent=2)


def verifier_cas_erreur() -> None:
    """Vérifie le rejet propre des cibles invalides ou hors périmètre."""
    print("\n=== Vérification des cas d'erreur / hors périmètre ===")
    cibles_invalides: list[tuple[str, int]] = [
        ("8.8.8.8", 80),
        ("127.0.0.2", 8000),
        ("999.0.0.1", 8000),
        ("127.0.0.1", 70000),
    ]
    for hote, port in cibles_invalides:
        try:
            scan_port(hote, port)
        except ValueError as err:
            print(f"[REFUSÉ] {(hote, port)} -> {err}")


def main() -> int:
    sortie_json = Path(__file__).resolve().parent / "résultats_scan.json"

    print(
        f"=== Scan TCP local ({RESEAU_AUTORISE}, timeout={TIMEOUT_DEFAUT}s, "
        f"essais={NB_ESSAIS}) ==="
    )
    try:
        resultats = scanner_plage_locale(
            RESEAU_AUTORISE, PORTS_BORNES, timeout=TIMEOUT_DEFAUT
        )
    except ValueError as err:
        print(f"[ERREUR PÉRIMÈTRE] {err}")
        return 1

    for (ip, port), infos in resultats.items():
        print(
            f"{ip}:{port:<5} -> {str(infos['etat']).upper():<11} | "
            f"service supposé : {infos['service_suppose']:<38} | "
            f"{infos['latence_ms']} ms"
        )

    # Démonstration d'accès direct via la clé tuple (ip, port) en mémoire
    cle_demo = ("127.0.0.1", 8000)
    print(
        f"\nAccès direct par clé tuple {cle_demo} -> "
        f"état={resultats[cle_demo]['etat']} "
        f"(service={resultats[cle_demo]['service_suppose']})"
    )

    exporter_json(resultats, sortie_json, timeout=TIMEOUT_DEFAUT)
    print(f"Export JSON généré : {sortie_json.name}")

    verifier_cas_erreur()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())