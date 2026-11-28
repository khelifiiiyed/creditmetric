"""
Module d'exportation de l'application CrediMetric.
Gère la génération des dossiers de simulation aux formats CSV, TXT et PDF.
"""

import csv


def exporter_resultats_vers_csv(
    bilan: dict, params_entree: dict, nom_fichier: str = "dossier_credit.csv"
) -> None:
    """Exporte les paramètres, la synthèse et le tableau d'amortissement en CSV (séparateur ';')."""
    entetes_tableau = [
        "Période",
        "Échéance Totale",
        "Échéance HC",
        "Intérêts",
        "Amortissement",
        "Assurance",
        "Capital Restant",
    ]
    with open(nom_fichier, mode="w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.writer(fichier, delimiter=";")
        ecrivain.writerow(["--- PARAMETRES DU CREDIT ---"])
        for cle, valeur in params_entree.items():
            ecrivain.writerow([cle, valeur])

        ecrivain.writerow([])
        ecrivain.writerow(["--- SYNTHESE FINANCIERE ---"])
        ecrivain.writerow(["Échéance Totale Moyenne", bilan["echeance_totale_moyenne"]])
        ecrivain.writerow(["Total Intérêts", bilan["total_interets"]])
        ecrivain.writerow(["Total Assurance", bilan["total_assurance"]])
        ecrivain.writerow(["Frais de Dossier", bilan["frais_dossier"]])
        ecrivain.writerow(["Coût Global du Crédit", bilan["cout_global_credit"]])
        if "taeg_approximatif" in bilan:
            ecrivain.writerow(["TAEG Approximatif (%)", bilan["taeg_approximatif"]])

        ecrivain.writerow([])
        ecrivain.writerow(["--- TABLEAU D'AMORTISSEMENT DETAILLE ---"])
        ecrivain.writerow(entetes_tableau)
        for ligne in bilan["tableau"]:
            ecrivain.writerow(
                [
                    ligne["periode"],
                    ligne["echeance_totale"],
                    ligne["echeance_hc"],
                    ligne["interets"],
                    ligne["amortissement"],
                    ligne["assurance"],
                    ligne["capital_restant"],
                ]
            )


def exporter_resultats_vers_txt(
    bilan: dict, params_entree: dict, nom_fichier: str = "dossier_credit.txt"
) -> None:
    """Exporte le dossier de simulation dans un fichier texte formaté et lisible."""
    with open(nom_fichier, "w", encoding="utf-8") as fichier:
        fichier.write("=" * 70 + "\n")
        fichier.write("                  DOSSIER DE SIMULATION DE CREDIT\n")
        fichier.write("=" * 70 + "\n\n")
        fichier.write("--- PARAMETRES DU CREDIT ---\n")
        for cle, valeur in params_entree.items():
            fichier.write(f"- {cle:<25} : {valeur}\n")

        fichier.write("\n--- SYNTHESE FINANCIERE ---\n")
        synthese_items = [
            ("Échéance Totale Moyenne", bilan["echeance_totale_moyenne"]),
            ("Total Intérêts", bilan["total_interets"]),
            ("Total Assurance", bilan["total_assurance"]),
            ("Frais de Dossier", bilan["frais_dossier"]),
            ("Coût Global du Crédit", bilan["cout_global_credit"]),
        ]
        for cle, valeur in synthese_items:
            fichier.write(f"- {cle:<25} : {valeur}\n")

        fichier.write("\n--- TABLEAU D'AMORTISSEMENT DETAILLE ---\n")
        fichier.write(
            f"{'Periode':<10} | {'Ech. Totale':<12} | {'Ech. HC':<10} | "
            f"{'Interets':<10} | {'Amort.':<10} | {'Assurance':<10} | {'Cap. Restant':<12}\n"
        )
        fichier.write("-" * 85 + "\n")
        for ligne in bilan["tableau"]:
            fichier.write(
                f"{str(ligne['periode']):<10} | "
                f"{str(ligne['echeance_totale']):<12} | "
                f"{str(ligne['echeance_hc']):<10} | "
                f"{str(ligne['interets']):<10} | "
                f"{str(ligne['amortissement']):<10} | "
                f"{str(ligne['assurance']):<10} | "
                f"{str(ligne['capital_restant']):<12}\n"
            )


def exporter_resultats_vers_pdf(
    bilan: dict, params_entree: dict, nom_fichier: str = "dossier_credit.pdf"
) -> None:
    """Exporte le dossier de simulation au format PDF multipage via QPrinter et QPainter."""
    from PyQt6.QtGui import QPainter, QFont
    from PyQt6.QtPrintSupport import QPrinter

    imprimante = QPrinter()
    imprimante.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
    imprimante.setOutputFileName(nom_fichier)

    peintre = QPainter()
    peintre.begin(imprimante)

    marge = 40
    hauteur_ligne = 20
    hauteur_page = imprimante.pageRect(QPrinter.Unit.DevicePixel).height()
    y = marge

    peintre.setFont(QFont("Arial", 14, QFont.Weight.Bold))
    peintre.drawText(marge, y, "Dossier de simulation de crédit — CrediMetric")
    y += hauteur_ligne * 2

    peintre.setFont(QFont("Arial", 10, QFont.Weight.Bold))
    peintre.drawText(marge, y, "Paramètres du crédit")
    y += hauteur_ligne
    peintre.setFont(QFont("Arial", 10))
    for cle, valeur in params_entree.items():
        peintre.drawText(marge, y, f"{cle} : {valeur}")
        y += hauteur_ligne
    y += hauteur_ligne

    peintre.setFont(QFont("Arial", 10, QFont.Weight.Bold))
    peintre.drawText(marge, y, "Synthèse financière")
    y += hauteur_ligne
    peintre.setFont(QFont("Arial", 10))
    lignes_synthese = [
        f"Échéance totale moyenne : {bilan['echeance_totale_moyenne']:.3f} TND",
        f"Total intérêts : {bilan['total_interets']:.3f} TND",
        f"Total assurance : {bilan['total_assurance']:.3f} TND",
        f"Frais de dossier : {bilan['frais_dossier']:.3f} TND",
        f"Coût global du crédit : {bilan['cout_global_credit']:.3f} TND",
    ]
    for texte in lignes_synthese:
        peintre.drawText(marge, y, texte)
        y += hauteur_ligne
    y += hauteur_ligne

    entetes = ["N°", "Date", "C.Restant", "C.Amorti", "Intérêt", "Ass Vie", "Ass Inc", "Total Éché."]
    positions_x = [marge, marge + 40, marge + 130, marge + 230, marge + 330, marge + 420, marge + 500, marge + 580]

    peintre.setFont(QFont("Arial", 10, QFont.Weight.Bold))
    for texte, x in zip(entetes, positions_x):
        peintre.drawText(x, y, texte)
    y += hauteur_ligne
    peintre.setFont(QFont("Arial", 9))

    for ligne in bilan["tableau"]:
        if y + hauteur_ligne > hauteur_page - marge:
            imprimante.newPage()
            y = marge
            peintre.setFont(QFont("Arial", 10, QFont.Weight.Bold))
            for texte, x in zip(entetes, positions_x):
                peintre.drawText(x, y, texte)
            y += hauteur_ligne
            peintre.setFont(QFont("Arial", 9))

        valeurs = [
            str(ligne["periode"]),
            ligne.get("date", "-"),
            f"{ligne['capital_restant']:.3f}",
            f"{ligne['amortissement']:.3f}",
            f"{ligne['interets']:.3f}",
            f"{ligne['assurance_vie']:.3f}",
            f"{ligne['assurance_incendie']:.3f}",
            f"{ligne['echeance_totale']:.3f}",
        ]
        for texte, x in zip(valeurs, positions_x):
            peintre.drawText(x, y, texte)
        y += hauteur_ligne

    peintre.end()
