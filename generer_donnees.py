"""Crée donnees.sql : une journée de trafic fictif, avec des attaques cachées dedans.

Les adresses d'Internet viennent des plages réservées aux exemples (RFC 5737).
"""
import random
from datetime import datetime, timedelta
from pathlib import Path

MACHINES = [(1, "serveur-web", "192.168.1.10"), (2, "serveur-dns", "192.168.1.20"),
            (3, "serveur-sql", "192.168.1.30")]
SERVICES = [(1, "HTTP", "TCP", 80), (2, "HTTPS", "TCP", 443), (3, "DNS", "UDP", 53),
            (4, "SSH", "TCP", 22), (5, "MySQL", "TCP", 3306), (6, "FTP", "TCP", 21),
            (7, "Telnet", "TCP", 23), (8, "SMTP", "TCP", 25), (9, "IMAP", "TCP", 143),
            (10, "SMB", "TCP", 445), (11, "RDP", "TCP", 3389), (12, "Proxy", "TCP", 8080)]
REGLES = [(1, "BLOQUER", "Liste noire 203.0.113.0/24"),
          (2, "AUTORISER", "HTTPS depuis partout"),
          (3, "AUTORISER", "HTTP depuis partout"),
          (4, "AUTORISER", "DNS depuis le réseau local"),
          (5, "AUTORISER", "SSH depuis le réseau local"),
          (6, "AUTORISER", "MySQL depuis le réseau local"),
          (7, "AUTORISER", "IMAP depuis le réseau local"),
          (8, "BLOQUER", "Tout le reste (par défaut)")]

NUMERO_MACHINE = {nom: numero for numero, nom, _ in MACHINES}
NUMERO_SERVICE = {nom: numero for numero, nom, _, _ in SERVICES}
JOUR = datetime(2026, 12, 1)
hasard = random.Random(2026)  # même graine, donc toujours les mêmes données


def regle_appliquee(ip, service):
    """Numéro de la première règle qui correspond, comme dans un vrai pare-feu."""
    if ip.startswith("203.0.113."):
        return 1
    if service in ("HTTPS", "HTTP"):
        return {"HTTPS": 2, "HTTP": 3}[service]
    if ip.startswith("192.168.1.") and service in ("DNS", "SSH", "MySQL", "IMAP"):
        return {"DNS": 4, "SSH": 5, "MySQL": 6, "IMAP": 7}[service]
    return 8


def en_journee():
    """Un moment au hasard, surtout entre 7 h et 22 h."""
    heure = hasard.choices(range(24), weights=[1] * 7 + [5] * 15 + [2] * 2)[0]
    return JOUR + timedelta(hours=heure, seconds=hasard.randrange(3600))


def trafic():
    """Tous les paquets de la journée : (moment, adresse, machine visée, service)."""
    paquets = []
    # Trafic normal : visiteurs du site, DNS du réseau local, site vers sa base, administration.
    for _ in range(230):
        ip = f"{hasard.choice(('198.51.100', '192.0.2'))}.{hasard.randint(1, 60)}"
        paquets.append((en_journee(), ip, "serveur-web", hasard.choice(("HTTPS", "HTTPS", "HTTPS", "HTTP"))))
    for _ in range(70):
        paquets.append((en_journee(), f"192.168.1.{hasard.randint(40, 60)}", "serveur-dns", "DNS"))
    for _ in range(60):
        paquets.append((en_journee(), "192.168.1.10", "serveur-sql", "MySQL"))
    for heure in (9, 14, 18):
        paquets.append((JOUR + timedelta(hours=heure, minutes=hasard.randrange(60)), "192.168.1.50", "serveur-web", "SSH"))
    # Bruit de fond d'Internet : des essais isolés, tous bloqués.
    for numero in range(100, 116):
        service = hasard.choice(("Telnet", "SMB", "RDP", "SMTP", "Proxy"))
        paquets.append((en_journee(), f"192.0.2.{numero}", hasard.choice(MACHINES)[1], service))
    # Une adresse de la liste noire essaie le site web.
    for _ in range(18):
        paquets.append((en_journee(), "203.0.113.9", "serveur-web", "HTTPS"))
    # Une adresse vise directement la base de données.
    for _ in range(6):
        paquets.append((en_journee(), "192.0.2.166", "serveur-sql", "MySQL"))
    # Attaque 1 : scan de ports, tous les services en quelques secondes.
    moment = JOUR + timedelta(hours=3, minutes=12, seconds=4)
    for _, service, _, _ in hasard.sample(SERVICES, len(SERVICES)):
        paquets.append((moment, "198.51.100.77", "serveur-web", service))
        moment += timedelta(seconds=hasard.randint(1, 4))
    # Attaque 2 : force brute, le même service essayé sans arrêt.
    moment = JOUR + timedelta(hours=22, minutes=41, seconds=5)
    for _ in range(45):
        paquets.append((moment, "192.0.2.200", "serveur-web", "SSH"))
        moment += timedelta(seconds=hasard.randint(2, 5))
    return sorted(paquets)


def insertion(table, colonnes, lignes):
    """Une commande INSERT avec une ligne par élément."""
    valeurs = ",\n".join("    " + repr(tuple(ligne)) for ligne in lignes)
    return f"INSERT INTO {table} ({colonnes}) VALUES\n{valeurs};\n"


def main():
    journal = [(f"{moment:%Y-%m-%d %H:%M:%S}", ip, NUMERO_MACHINE[machine], NUMERO_SERVICE[service],
                regle_appliquee(ip, service)) for moment, ip, machine, service in trafic()]
    texte = "\n".join(["-- Données fictives, créées par generer_donnees.py\n",
                       insertion("machines", "id, nom, ip", MACHINES),
                       insertion("services", "id, nom, protocole, port", SERVICES),
                       insertion("regles", "id, action, description", REGLES),
                       insertion("journal", "date_heure, ip_source, machine_id, service_id, regle_id", journal)])
    (Path(__file__).parent / "donnees.sql").write_text(texte, encoding="utf-8", newline="\n")
    print(f"{len(journal)} paquets écrits dans donnees.sql")


if __name__ == "__main__":
    main()
