# CrediMetric — Simulateur de Crédit Bancaire

Application de bureau développée en **Python / PyQt6** dans le cadre du mini-projet de la matière **Outils de Travail Collaboratif (Génie Logiciel et Données)** — L2-CS, Institut Supérieur d'Informatique (ISI), Université Tunis El Manar (AU 2026/2027).

## Fonctionnalités principales
- **Simulation complète de crédit** à échéances constantes (capital, taux annuel, durée en mois/trimestres/semestres/années, date de départ).
- **Frais additionnels** : assurance vie (‰ du capital), assurance incendie (‰ de l'investissement), frais de dossier fixes.
- **Tableau d'amortissement détaillé** période par période et **synthèse financière** (échéance moyenne, total intérêts, total assurances, coût global, TAEG approximatif).
- **Visualisation graphique** de la répartition des coûts (histogramme intégré).
- **Résolution d'une valeur manquante** (capital, échéance, taux par dichotomie ou durée par logarithme) avec transfert direct vers le simulateur.
- **Exports multi-formats** : CSV, TXT et PDF multipage.

## Architecture du projet (3 couches)
```
CrediMetric/
├── main.py              # Couche Présentation (IHM PyQt6)
├── metier.py            # Couche Métier (calculs financiers & dichotomie)
├── export.py            # Couche Export (CSV, TXT, PDF)
├── test_metier.py       # Tests unitaires & d'intégration (unittest)
├── simulateur.ui        # Maquette Qt Designer — fenêtre principale
├── dialogue.ui          # Maquette Qt Designer — fenêtre « Info manquante »
├── modern_style.qss     # Feuille de style QSS
├── ico.ico              # Icône de l'application
├── CrediMetric.spec     # Configuration PyInstaller (.exe)
└── requirements.txt     # Dépendances Python
```

## Installation et exécution
```bash
# 1. Cloner le dépôt
git clone https://github.com/khelifiiiyed/CrediMetric
cd CrediMetric

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Lancer l'application
python main.py
```

## Exécution des tests unitaires
```bash
python -m unittest test_metier.py -v
```

## Packaging Windows (.exe)
```bash
pyinstaller CrediMetric.spec
```

## Auteur
- **Khelifi Mohamed Iyed** — L2-CS, ISI (Université Tunis El Manar)
- **Enseignante** : Dr. Zakia Zouaghia