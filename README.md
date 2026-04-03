# Système d'Analyse Hydro-Météorologique - Bordeaux 2025

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy)
![Matplotlib](https://img.shields.io/badge/Matplotlib-11557c?style=for-the-badge&logo=python)

Ce projet est une application logicielle développée en Python orienté objet (POO). Il vise à analyser les données hydrologiques (niveaux de la Garonne) et météorologiques (précipitations, vent, températures) de la ville de Bordeaux pour l'année 2025 afin d'évaluer les risques de crues et de tempêtes.

Projet réalisé dans le cadre de la Licence 3 MIAGE à l'Université de Bordeaux.

## Fonctionnalités

- **Ingestion & Fusion de données :** Traitement robuste de plusieurs fichiers CSV avec gestion des valeurs manquantes.
- **Moteur d'Alerte :** Algorithme calculant un indice de risque quotidien basé sur des règles croisées (niveau d'eau, précipitations, rafales de vent).
- **Classification Automatique :** Catégorisation des événements (CRUE, VIGILANCE HYDROLOGIQUE, VENT, METEO).
- **Calculs Statistiques Vectorisés :** Utilisation de NumPy pour des performances optimales sur l'ensemble du dataset annuel.
- **Data Visualisation :** Génération automatique d'un histogramme annuel des risques via Matplotlib.

## Architecture du code (UML)

Le système repose sur 3 classes principales garantissant une séparation stricte des responsabilités (Single Responsibility Principle) :
- `DailyObservation` : Modélisation des données d'une journée.
- `Alert` : Représentation d'un événement à risque.
- `HydroMeteoManagement` : Orchestrateur principal (fusion des données, calculs, statistiques).

<img src="docs/diagramme_uml.png" alt="Diagramme UML" width="500"/>

## Résultats et Visualisation

Le système génère un rapport statistique complet ainsi qu'un histogramme mettant en évidence la saisonnalité des risques (crues hivernales/printanières).

<img src="output/indice_risque_quotidien_bordeaux_2025.png" alt="Histogramme des risques" width="800"/>

## Installation et Utilisation

1. Clonez ce dépôt :
   ```bash
   git clone https://github.com/msq15/hydro-meteo-bordeaux.git
   ```
2. Installez les dépendances requises :
   ```bash
   pip install numpy matplotlib
   ```
3. Lancez le script principal depuis la racine du projet :
   ```bash
   python src/main.py
   ```

## Auteurs
* Mohammed SQUALLI HOUSSAINI
* Ayoub IDALI