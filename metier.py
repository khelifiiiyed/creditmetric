"""
Module métier de l'application CrediMetric.
Contient la logique pure de calcul financier (tableau d'amortissement,
synthèse financière, TAEG approximatif et résolution d'une inconnue),
indépendamment de toute interface graphique.
"""

import math


def _periodes_par_an(duree_unite: str) -> int:
    """Retourne le nombre de périodes par an selon l'unité choisie."""
    mapping = {
        "Mois": 12,
        "Trimestres": 4,
        "Semestres": 2,
        "Années": 1,
    }
    return mapping.get(duree_unite, 12)


def calculer_taeg_approximatif(
    cout_global: float, capital: float, duree_valeur: float, duree_unite: str
) -> float:
    """
    Calcule le Taux Annuel Effectif Global (TAEG) approximatif en pourcentage.

    Args:
        cout_global: Coût total du crédit (intérêts + assurances + frais) en TND.
        capital: Montant emprunté en TND.
        duree_valeur: Nombre de périodes.
        duree_unite: Unité de durée ("Mois", "Trimestres", "Semestres", "Années").

    Returns:
        TAEG approximatif arrondi à 3 décimales (en %).
    """
    n_par_an = _periodes_par_an(duree_unite)
    duree_en_annees = duree_valeur / n_par_an
    if capital <= 0 or duree_en_annees <= 0:
        return 0.0
    return round((cout_global / (capital * duree_en_annees)) * 100, 3)


def calculer_credit_complet(
    capital: float,
    taux_annuel: float,
    duree_valeur: int,
    duree_unite: str,
    taux_assurance_vie: float = 0.0,
    investissement: float = 0.0,
    taux_assurance_incendie: float = 0.0,
    frais_dossier: float = 0.0,
) -> dict:
    """
    Calcule la synthèse financière et le tableau d'amortissement complet
    selon la méthode des échéances constantes (« à la française »).

    Args:
        capital: Montant emprunté (> 0) en TND.
        taux_annuel: Taux d'intérêt annuel nominal (>= 0) en %.
        duree_valeur: Nombre de périodes (> 0).
        duree_unite: "Mois", "Trimestres", "Semestres" ou "Années".
        taux_assurance_vie: Taux annuel d'assurance vie en ‰ du capital (>= 0).
        investissement: Valeur du bien assuré contre l'incendie en TND (>= 0).
        taux_assurance_incendie: Taux annuel d'assurance incendie en ‰ (>= 0).
        frais_dossier: Frais de dossier fixes en TND (>= 0).

    Returns:
        Dictionnaire contenant les indicateurs de synthèse, le TAEG approximatif
        et la liste des lignes du tableau d'amortissement.

    Raises:
        ValueError: Si les paramètres ne respectent pas les règles de gestion.
    """
    if capital <= 0 or duree_valeur <= 0:
        raise ValueError("Le capital et la durée doivent être strictement positifs.")
    if any(
        v < 0
        for v in (
            taux_annuel,
            taux_assurance_vie,
            investissement,
            taux_assurance_incendie,
            frais_dossier,
        )
    ):
        raise ValueError("Les taux, l'investissement et les frais ne peuvent pas être négatifs.")

    n_par_an = _periodes_par_an(duree_unite)
    n = max(1, round(duree_valeur))
    taux_periodique = (taux_annuel / 100.0) / n_par_an

    if taux_periodique == 0:
        echeance_hc = capital / n
    else:
        echeance_hc = capital * taux_periodique / (1 - (1 + taux_periodique) ** -n)

    assurance_vie_periodique = (
        (capital * (taux_assurance_vie / 1000.0)) / n_par_an
        if taux_assurance_vie > 0
        else 0.0
    )
    assurance_incendie_periodique = (
        (investissement * (taux_assurance_incendie / 1000.0)) / n_par_an
        if investissement > 0 and taux_assurance_incendie > 0
        else 0.0
    )
    assurance_periodique = assurance_vie_periodique + assurance_incendie_periodique
    echeance_totale = echeance_hc + assurance_periodique

    capital_restant = capital
    total_interets = 0.0
    total_assurance = 0.0
    tableau_amortissement = []

    for periode in range(1, n + 1):
        interets = capital_restant * taux_periodique
        amortissement = echeance_hc - interets
        capital_restant -= amortissement
        if capital_restant < 1e-9:
            capital_restant = 0.0

        total_interets += interets
        total_assurance += assurance_periodique

        tableau_amortissement.append(
            {
                "periode": periode,
                "echeance_totale": round(echeance_totale, 3),
                "echeance_hc": round(echeance_hc, 3),
                "interets": round(interets, 3),
                "amortissement": round(amortissement, 3),
                "assurance": round(assurance_periodique, 3),
                "assurance_vie": round(assurance_vie_periodique, 3),
                "assurance_incendie": round(assurance_incendie_periodique, 3),
                "capital_restant": round(capital_restant, 3),
            }
        )

    cout_total_credit = total_interets + total_assurance + frais_dossier
    taeg = calculer_taeg_approximatif(cout_total_credit, capital, n, duree_unite)

    return {
        "echeance_totale_moyenne": round(echeance_totale, 3),
        "total_interets": round(total_interets, 3),
        "total_assurance": round(total_assurance, 3),
        "frais_dossier": round(frais_dossier, 3),
        "cout_global_credit": round(cout_total_credit, 3),
        "taeg_approximatif": taeg,
        "tableau": tableau_amortissement,
    }


def trouver_inconnue(
    capital, echeance, taux_annuel, duree, periodicite: str = "Mois"
):
    """
    Calcule le paramètre manquant (None) parmi capital, échéance, taux annuel
    et durée à partir des trois autres valeurs connues.

    - Capital, échéance, durée : résolution analytique directe.
    - Taux annuel : recherche par dichotomie (100 itérations).

    Returns:
        float arrondi à 2 décimales, ou str commençant par "Erreur" si impossible.
    """
    n_par_an = _periodes_par_an(periodicite)
    try:
        if taux_annuel is None:
            minimal = capital / duree
            if echeance <= minimal:
                return (
                    f"Erreur: échéance trop faible "
                    f"(minimum requis : {round(minimal, 3)} TND par période)"
                )
            t_min, t_max = 1e-6, 1.0
            for _ in range(100):
                t_mid = (t_min + t_max) / 2
                echeance_simulee = capital * t_mid / (1 - (1 + t_mid) ** -duree)
                if echeance_simulee > echeance:
                    t_max = t_mid
                else:
                    t_min = t_mid
            return round((t_mid * n_par_an) * 100, 2)

        elif echeance is None:
            t_periodique = (taux_annuel / 100.0) / n_par_an
            if t_periodique == 0:
                return round(capital / duree, 2)
            echeance_trouvee = (
                capital * t_periodique / (1 - (1 + t_periodique) ** -duree)
            )
            return round(echeance_trouvee, 2)

        elif capital is None:
            t_periodique = (taux_annuel / 100.0) / n_par_an
            if t_periodique == 0:
                return round(echeance * duree, 2)
            capital_trouve = (
                echeance * (1 - (1 + t_periodique) ** -duree) / t_periodique
            )
            return round(capital_trouve, 2)

        elif duree is None:
            t_periodique = (taux_annuel / 100.0) / n_par_an
            if t_periodique == 0:
                if echeance <= 0:
                    return "Erreur: L'échéance doit être supérieure à 0."
                return round(capital / echeance, 2)
            terme = 1 - (capital * t_periodique / echeance)
            if terme <= 0:
                return "Erreur: L'échéance est trop faible pour rembourser les intérêts."
            periodes_trouvees = -math.log(terme) / math.log(1 + t_periodique)
            return round(periodes_trouvees, 2)

        return "Erreur: aucune inconnue spécifiée."
    except Exception as e:
        return f"Erreur de calcul : {e}"
