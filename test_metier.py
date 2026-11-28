"""
Suite de tests unitaires et fonctionnels pour la couche métier et export de CrediMetric.
Exécution : python -m unittest test_metier.py -v
"""

import os
import tempfile
import unittest

from metier import calculer_credit_complet, trouver_inconnue, calculer_taeg_approximatif
from export import exporter_resultats_vers_csv, exporter_resultats_vers_txt


class TestCalculCredit(unittest.TestCase):
    """Tests unitaires du moteur d'amortissement (calculer_credit_complet)."""

    def test_simulation_reference_50000_5ans(self):
        """Vérifie le scénario de référence (50 000 TND, 7.5%, 5 ans, assurances + frais)."""
        bilan = calculer_credit_complet(
            capital=50000,
            taux_annuel=7.5,
            duree_valeur=5,
            duree_unite="Années",
            taux_assurance_vie=3.0,
            investissement=50000,
            taux_assurance_incendie=1.5,
            frais_dossier=250,
        )
        self.assertEqual(len(bilan["tableau"]), 5)
        self.assertAlmostEqual(bilan["echeance_totale_moyenne"], 12583.236, places=2)
        self.assertAlmostEqual(bilan["total_interets"], 11791.179, places=2)
        self.assertAlmostEqual(bilan["total_assurance"], 1125.000, places=2)
        self.assertAlmostEqual(bilan["cout_global_credit"], 13166.179, places=2)
        self.assertEqual(bilan["tableau"][-1]["capital_restant"], 0.0)

    def test_taux_zero(self):
        """Vérifie le cas limite d'un crédit à taux 0 %."""
        bilan = calculer_credit_complet(12000, 0.0, 12, "Mois")
        self.assertEqual(bilan["echeance_totale_moyenne"], 1000.0)
        self.assertEqual(bilan["total_interets"], 0.0)
        self.assertEqual(bilan["cout_global_credit"], 0.0)
        self.assertEqual(bilan["tableau"][-1]["capital_restant"], 0.0)

    def test_periodicites_multiples(self):
        """Vérifie la cohérence des périodicités (Mois, Trimestres, Semestres, Années)."""
        for unite, n in [("Mois", 24), ("Trimestres", 8), ("Semestres", 4), ("Années", 2)]:
            bilan = calculer_credit_complet(10000, 6.0, n, unite)
            self.assertEqual(len(bilan["tableau"]), n)
            self.assertEqual(bilan["tableau"][-1]["capital_restant"], 0.0)

    def test_validation_capital_invalide(self):
        """Vérifie qu'un capital nul ou négatif lève une ValueError."""
        with self.assertRaises(ValueError):
            calculer_credit_complet(0, 5.0, 12, "Mois")
        with self.assertRaises(ValueError):
            calculer_credit_complet(-5000, 5.0, 12, "Mois")

    def test_validation_duree_et_taux_negatifs(self):
        """Vérifie que des durées <= 0 ou taux/frais < 0 lèvent une ValueError."""
        with self.assertRaises(ValueError):
            calculer_credit_complet(10000, 5.0, 0, "Mois")
        with self.assertRaises(ValueError):
            calculer_credit_complet(10000, -2.0, 12, "Mois")
        with self.assertRaises(ValueError):
            calculer_credit_complet(10000, 5.0, 12, "Mois", frais_dossier=-50)


class TestResolutionInconnue(unittest.TestCase):
    """Tests unitaires de la résolution d'une valeur manquante (trouver_inconnue)."""

    def test_trouver_echeance(self):
        ech = trouver_inconnue(10000, None, 6.0, 12, "Mois")
        self.assertAlmostEqual(ech, 860.66, places=2)

    def test_trouver_capital(self):
        cap = trouver_inconnue(None, 860.664, 6.0, 12, "Mois")
        self.assertAlmostEqual(cap, 10000.0, delta=0.5)

    def test_trouver_taux_dichotomie(self):
        taux = trouver_inconnue(10000, 860.664, None, 12, "Mois")
        self.assertAlmostEqual(taux, 6.0, delta=0.05)

    def test_trouver_duree_logarithme(self):
        duree = trouver_inconnue(10000, 860.664, 6.0, None, "Mois")
        self.assertAlmostEqual(duree, 12.0, delta=0.05)

    def test_echeance_trop_faible_pour_taux(self):
        res = trouver_inconnue(10000, 500, None, 12, "Mois")
        self.assertIsInstance(res, str)
        self.assertIn("Erreur", res)

    def test_echeance_trop_faible_pour_duree(self):
        res = trouver_inconnue(100000, 100, 12.0, None, "Mois")
        self.assertIsInstance(res, str)
        self.assertIn("Erreur", res)


class TestExportEtTAEG(unittest.TestCase):
    """Tests d'intégration sur les exports CSV/TXT et le calcul du TAEG."""

    def test_taeg_approximatif(self):
        taeg = calculer_taeg_approximatif(13166.179, 50000, 5, "Années")
        self.assertAlmostEqual(taeg, 5.266, places=2)

    def test_export_csv_et_txt(self):
        bilan = calculer_credit_complet(20000, 8.0, 12, "Mois", frais_dossier=100)
        params = {"Montant du crédit": 20000, "Taux d'intérêt annuel (%)": 8.0}
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = os.path.join(tmp, "test.csv")
            txt_path = os.path.join(tmp, "test.txt")
            exporter_resultats_vers_csv(bilan, params, csv_path)
            exporter_resultats_vers_txt(bilan, params, txt_path)
            self.assertTrue(os.path.exists(csv_path) and os.path.getsize(csv_path) > 100)
            self.assertTrue(os.path.exists(txt_path) and os.path.getsize(txt_path) > 100)


if __name__ == "__main__":
    unittest.main()
