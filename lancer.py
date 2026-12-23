"""Crée la base de données, puis affiche le résultat de chaque requête."""
import re
import sqlite3
from pathlib import Path

DOSSIER = Path(__file__).parent


def creer_base(fichier=":memory:"):
    """Renvoie une base neuve, avec ses tables et ses données."""
    base = sqlite3.connect(fichier)
    base.execute("PRAGMA foreign_keys = ON")  # sinon SQLite ne vérifie pas les clés étrangères
    for nom in ("schema.sql", "donnees.sql"):
        base.executescript((DOSSIER / nom).read_text(encoding="utf-8"))
    return base


def lire_requetes():
    """Découpe requetes.sql : numéro -> (titre, requête)."""
    texte = (DOSSIER / "requetes.sql").read_text(encoding="utf-8")
    morceaux = re.split(r"^-- (\d+)\. (.*)$", texte, flags=re.MULTILINE)[1:]
    return {int(numero): (titre, sql)
            for numero, titre, sql in zip(morceaux[::3], morceaux[1::3], morceaux[2::3])}


def afficher(resultat):
    """Affiche un résultat sous forme de tableau."""
    lignes = [[colonne[0] for colonne in resultat.description]]
    lignes += [[str(valeur) for valeur in ligne] for ligne in resultat]
    largeurs = [max(len(valeur) for valeur in colonne) for colonne in zip(*lignes)]
    lignes.insert(1, ["-" * largeur for largeur in largeurs])
    for ligne in lignes:
        print("   " + "  ".join(valeur.ljust(largeur) for valeur, largeur in zip(ligne, largeurs)).rstrip())


def main():
    fichier = DOSSIER / "journal.db"
    fichier.unlink(missing_ok=True)  # on repart d'une base neuve
    base = creer_base(fichier)
    for numero, (titre, sql) in lire_requetes().items():
        print(f"\n{numero}. {titre}")
        afficher(base.execute(sql))
    base.close()


if __name__ == "__main__":
    main()
