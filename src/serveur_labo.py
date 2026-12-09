#!/usr/bin/env python3
from __future__ import annotations

import socket
import threading
import time

HOST = "127.0.0.1"
PORTS = (8000, 8001, 8002)


def ecouter_port(port: int, stop_event: threading.Event, sock: socket.socket) -> None:
    """Accepte les connexions TCP entrantes sur 127.0.0.1 jusqu'à l'arrêt."""
    while not stop_event.is_set():
        try:
            conn, _ = sock.accept()
            with conn:
                pass
        except TimeoutError:
            continue
        except OSError:
            break


def main() -> int:
    stop_event = threading.Event()
    sockets_ouverts: list[socket.socket] = []
    threads: list[threading.Thread] = []

    try:
        for port in PORTS:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind((HOST, port))
            except OSError as err:
                print(f"[ERREUR] Port {port} déjà occupé sur {HOST} : {err}")
                s.close()
                raise SystemExit(1) from err

            s.listen(5)
            s.settimeout(0.5)
            sockets_ouverts.append(s)

            t = threading.Thread(
                target=ecouter_port, args=(port, stop_event, s), daemon=True
            )
            t.start()
            threads.append(t)
            print(f"[LABO] Service simulé actif sur {HOST}:{port}")

        print("\nServeur de laboratoire prêt. Appuyez sur Ctrl+C pour arrêter.")
        while not stop_event.is_set():
            time.sleep(0.2)

    except KeyboardInterrupt:
        print("\n[LABO] Arrêt demandé par l'utilisateur...")
    finally:
        stop_event.set()
        for s in sockets_ouverts:
            s.close()
        for t in threads:
            t.join(timeout=1.0)
        print("[LABO] Tous les ports sont fermés.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())