"""
Point d'entrée de l'application CrediMetric (Couche Présentation / IHM).
Charge les interfaces Qt Designer (simulateur.ui, dialogue.ui), applique la feuille
de style QSS et relie les actions utilisateur aux couches métier et export.
"""

import sys
from pathlib import Path

from PyQt6.uic import loadUi
from PyQt6.QtWidgets import (
    QApplication,
    QHeaderView,
    QMessageBox,
    QFileDialog,
    QTableWidgetItem,
    QGraphicsScene,
    QGraphicsRectItem,
)
from PyQt6.QtCore import QDate, QUrl
from PyQt6.QtGui import QColor, QBrush, QPen, QIcon, QDesktopServices

from metier import calculer_credit_complet, trouver_inconnue
from export import (
    exporter_resultats_vers_csv,
    exporter_resultats_vers_txt,
    exporter_resultats_vers_pdf,
)


def resource_path(relative_path: str) -> Path:
    """Résout le chemin des ressources en mode développement ou exécutable PyInstaller."""
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / relative_path
    return Path(__file__).parent / relative_path


def dessiner_graphique(window, bilan: dict) -> None:
    """Dessine un histogramme comparatif (Intérêts, Assurance, Frais) dans la vue graphique."""
    scene = QGraphicsScene()
    window.graphicsView.setScene(scene)

    valeurs = {
        "Intérêts": bilan["total_interets"],
        "Assurance": bilan["total_assurance"],
        "Frais": bilan["frais_dossier"],
    }
    couleurs = {
        "Intérêts": QColor("#D9534F"),
        "Assurance": QColor("#5CB85C"),
        "Frais": QColor("#337AB7"),
    }

    hauteur_max = 120
    largeur_barre = 45
    espacement = 25
    maximum = max(valeurs.values()) if max(valeurs.values()) > 1 else 1
    x = 10

    for nom, valeur in valeurs.items():
        hauteur_barre = (valeur / maximum) * hauteur_max
        rectangle = QGraphicsRectItem(x, hauteur_max - hauteur_barre, largeur_barre, hauteur_barre)
        rectangle.setBrush(QBrush(couleurs[nom]))
        rectangle.setPen(QPen(QColor("black")))
        scene.addItem(rectangle)

        etiquette_valeur = scene.addText(f"{valeur:.0f}")
        etiquette_valeur.setDefaultTextColor(QColor("black"))
        etiquette_valeur.setPos(x, hauteur_max - hauteur_barre - 18)

        etiquette_nom = scene.addText(nom)
        etiquette_nom.setDefaultTextColor(QColor("black"))
        etiquette_nom.setPos(x - 5, hauteur_max + 5)

        x += largeur_barre + espacement

    scene.setSceneRect(0, 0, x, hauteur_max + 30)


def main():
    """Initialise l'application PyQt6 et connecte les événements utilisateur."""
    bilan = None
    params_entree = None

    app = QApplication(sys.argv)
    icone = QIcon(str(resource_path("ico.ico")))
    app.setWindowIcon(icone)

    window = loadUi(resource_path("simulateur.ui"))
    window.setWindowIcon(icone)
    window.date.setDate(QDate.currentDate())

    header = window.tableWidget.horizontalHeader()
    header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

    qss_path = resource_path("modern_style.qss")
    if qss_path.exists():
        app.setStyleSheet(qss_path.read_text(encoding="utf-8"))

    window.bt1.setProperty("variant", "primary")
    window.bt2.setProperty("variant", "secondary")
    window.bt3.setProperty("variant", "neutral")
    for btn in (window.bt1, window.bt2, window.bt3):
        btn.style().unpolish(btn)
        btn.style().polish(btn)

    def clear_results():
        nonlocal bilan, params_entree
        for lbl in (window.ctt, window.it, window.at, window.frais, window.mm, window.TAEG):
            lbl.setText("_")
        window.tableWidget.setRowCount(0)
        window.graphicsView.setScene(QGraphicsScene())
        bilan = None
        params_entree = None

    def lancer_simulation():
        nonlocal bilan, params_entree
        try:
            capital = float(window.capital.text())
            taux_annuel = float(window.taux_annuel.text())
            taux_ass_vie = float(window.taux_assurance_annuel.text()) if window.taux_assurance_annuel.text() else 0.0
            investissement = float(window.investissement.text()) if window.investissement.text() else 0.0
            taux_ass_inc = float(window.taux_assurance_incendie.text()) if window.taux_assurance_incendie.text() else 0.0
            frais_dossier = float(window.frais_dossier.text()) if window.frais_dossier.text() else 0.0
        except ValueError:
            QMessageBox.warning(
                window,
                "Paramètres invalides",
                "Veuillez entrer des valeurs numériques valides pour le montant du crédit et le taux d'intérêt.",
            )
            return

        duree_valeur = int(window.duree.value())
        duree_unite = window.duree_unite.currentText()

        try:
            bilan = calculer_credit_complet(
                capital, taux_annuel, duree_valeur, duree_unite,
                taux_ass_vie, investissement, taux_ass_inc, frais_dossier,
            )
        except ValueError as err:
            QMessageBox.warning(window, "Paramètres invalides", str(err))
            return

        date_debut = window.date.date()
        params_entree = {
            "Montant du crédit": capital,
            "Taux d'intérêt annuel (%)": taux_annuel,
            "Durée": f"{duree_valeur} {duree_unite}",
            "Taux d'assurance vie (‰)": taux_ass_vie,
            "Investissement": investissement,
            "Taux d'assurance incendie (‰)": taux_ass_inc,
            "Frais de dossier": frais_dossier,
            "Date de début": date_debut.toString("dd/MM/yyyy"),
        }

        window.ctt.setText(f"{bilan['cout_global_credit']:.3f} TND")
        window.it.setText(f"{bilan['total_interets']:.3f} TND")
        window.at.setText(f"{bilan['total_assurance']:.3f} TND")
        window.frais.setText(f"{bilan['frais_dossier']:.3f} TND")
        window.mm.setText(f"{bilan['echeance_totale_moyenne']:.3f} TND")
        window.TAEG.setText(f"{bilan['taeg_approximatif']:.3f} %")

        tableau = bilan["tableau"]
        window.tableWidget.setRowCount(0)
        window.tableWidget.verticalHeader().setVisible(False)
        window.tableWidget.setRowCount(len(tableau))

        for idx, ligne in enumerate(tableau):
            if duree_unite == "Mois":
                date_ligne = date_debut.addMonths(ligne["periode"])
            elif duree_unite == "Trimestres":
                date_ligne = date_debut.addMonths(ligne["periode"] * 3)
            elif duree_unite == "Semestres":
                date_ligne = date_debut.addMonths(ligne["periode"] * 6)
            else:
                date_ligne = date_debut.addYears(ligne["periode"])

            ligne["date"] = date_ligne.toString("dd/MM/yyyy")
            valeurs_ligne = [
                str(ligne["periode"]),
                ligne["date"],
                f"{ligne['capital_restant']:.3f}",
                f"{ligne['amortissement']:.3f}",
                f"{ligne['interets']:.3f}",
                f"{ligne['assurance_vie']:.3f}",
                f"{ligne['assurance_incendie']:.3f}",
                f"{ligne['echeance_totale']:.3f}",
            ]
            for col, texte in enumerate(valeurs_ligne):
                window.tableWidget.setItem(idx, col, QTableWidgetItem(texte))

        dessiner_graphique(window, bilan)

    def ouvrir_dialogue_inconnue():
        view = loadUi(resource_path("dialogue.ui"))

        def calculer_inconnue():
            try:
                cap = float(view.capital.text()) if view.capital.text() else None
                ech = float(view.echeance.text()) if view.echeance.text() else None
                taux = float(view.taux.text()) if view.taux.text() else None
                dur = float(view.duree_mois.text()) if view.duree_mois.text() else None
                per = view.periodicite.currentText()
            except ValueError:
                QMessageBox.warning(view, "Valeurs invalides", "Veuillez entrer des valeurs numériques valides.")
                return

            if (cap is not None and cap <= 0) or (ech is not None and ech <= 0) or (dur is not None and dur <= 0):
                QMessageBox.warning(view, "Valeurs invalides", "Capital, échéance et durée doivent être > 0.")
                return
            if taux is not None and taux < 0:
                QMessageBox.warning(view, "Valeurs invalides", "Le taux ne peut pas être négatif.")
                return

            inconnues = [k for k, v in {"capital": cap, "echeance": ech, "taux": taux, "duree": dur}.items() if v is None]
            if len(inconnues) != 1:
                QMessageBox.warning(view, "Erreur", "Vous devez laisser EXACTEMENT une seule case vide.")
                return

            res = trouver_inconnue(cap, ech, taux, dur, per)
            if isinstance(res, str) and "Erreur" in res:
                QMessageBox.warning(view, "Erreur de calcul", res)
                return

            if cap is None:
                view.capital.setText(str(res))
            elif ech is None:
                view.echeance.setText(str(res))
            elif taux is None:
                view.taux.setText(str(res))
            elif dur is None:
                view.duree_mois.setText(str(res))

        def transferer_vers_simulateur():
            try:
                if view.capital.text():
                    window.capital.setText(view.capital.text())
                if view.taux.text():
                    window.taux_annuel.setText(view.taux.text())
                if view.duree_mois.text():
                    window.duree.setValue(max(1, round(float(view.duree_mois.text()))))
                    window.duree_unite.setCurrentText(view.periodicite.currentText())
                view.accept()
                lancer_simulation()
            except Exception as err:
                QMessageBox.warning(view, "Erreur de transition", str(err))

        view.calc.clicked.connect(calculer_inconnue)
        view.transition.clicked.connect(transferer_vers_simulateur)
        view.exec()

    def exporter_generique(fmt: str, filtre: str, nom_defaut: str, fn_export):
        if bilan is None:
            QMessageBox.warning(window, "Export impossible", "Veuillez d'abord lancer un calcul.")
            return
        chemin, _ = QFileDialog.getSaveFileName(window, f"Exporter en {fmt}", nom_defaut, filtre)
        if not chemin:
            return
        try:
            fn_export(bilan, params_entree, chemin)
            QMessageBox.information(window, "Export réussi", f"Fichier exporté :\n{chemin}")
            QDesktopServices.openUrl(QUrl.fromLocalFile(chemin))
        except Exception as err:
            QMessageBox.warning(window, "Erreur d'export", str(err))

    def reinitialiser():
        for field in (
            window.capital, window.taux_annuel, window.taux_assurance_annuel,
            window.investissement, window.taux_assurance_incendie, window.frais_dossier,
        ):
            field.clear()
        window.duree.setValue(20)
        window.duree_unite.setCurrentText("Mois")
        window.date.setDate(QDate.currentDate())
        clear_results()

    # Connexion des signaux
    for w in (
        window.capital, window.taux_annuel, window.taux_assurance_annuel,
        window.investissement, window.taux_assurance_incendie, window.frais_dossier,
    ):
        w.textChanged.connect(clear_results)
    window.duree.valueChanged.connect(clear_results)
    window.duree_unite.currentTextChanged.connect(clear_results)
    window.date.dateChanged.connect(clear_results)

    window.btC.clicked.connect(lancer_simulation)
    window.bt1.clicked.connect(ouvrir_dialogue_inconnue)
    window.bt2.clicked.connect(lambda: exporter_generique("CSV", "Fichiers CSV (*.csv)", "dossier_credit.csv", exporter_resultats_vers_csv))
    window.bt3.clicked.connect(lambda: exporter_generique("TXT", "Fichiers TXT (*.txt)", "dossier_credit.txt", exporter_resultats_vers_txt))
    window.bt4.clicked.connect(lambda: exporter_generique("PDF", "Fichiers PDF (*.pdf)", "dossier_credit.pdf", exporter_resultats_vers_pdf))
    window.bt5.clicked.connect(reinitialiser)
    window.bt6.clicked.connect(window.close)

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
