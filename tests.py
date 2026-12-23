"""Tests automatiques. Pour les lancer : python -m unittest tests"""
import sqlite3
import unittest

from lancer import creer_base, lire_requetes


class TestJournal(unittest.TestCase):
    def setUp(self):
        self.base = creer_base()
        self.addCleanup(self.base.close)

    def resultat(self, numero):
        return self.base.execute(lire_requetes()[numero][1]).fetchall()

    def test_une_regle_inconnue_est_refusee(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.base.execute("""INSERT INTO journal (date_heure, ip_source, machine_id, service_id, regle_id)
                                 VALUES ('2026-12-01 12:00:00', '192.0.2.1', 1, 1, 99)""")

    def test_une_action_inconnue_est_refusee(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.base.execute("INSERT INTO regles VALUES (9, 'PEUT-ETRE', 'Règle de test')")

    def test_tous_les_paquets_sont_comptes(self):
        total = self.base.execute("SELECT COUNT(*) FROM journal").fetchone()[0]
        self.assertEqual(sum(ligne[1] for ligne in self.resultat(1)), total)

    def test_le_scan_de_ports_est_trouve(self):
        self.assertEqual([ligne[0] for ligne in self.resultat(4)], ["198.51.100.77"])

    def test_la_force_brute_est_trouvee(self):
        self.assertEqual({ligne[0] for ligne in self.resultat(5)}, {"192.0.2.200"})

    def test_la_regle_inutile_est_trouvee(self):
        self.assertEqual([ligne[0] for ligne in self.resultat(6)], [7])

    def test_l_attaquant_qui_est_passe_est_trouve(self):
        self.assertEqual([ligne[0] for ligne in self.resultat(7)], ["198.51.100.77"])


if __name__ == "__main__":
    unittest.main()
