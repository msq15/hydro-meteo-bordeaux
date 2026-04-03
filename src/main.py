#############################################
# Fichier main.py                           #
#############################################
from hydro_meteo_management import HydroMeteoManagement

if __name__ == "__main__":
    manager = HydroMeteoManagement()

    # Chargement des données
    print("\n>>> Chargement des données...")
    manager.charger_donnees(
        "data/hydro_bordeaux_2025.csv",
        "data/meteo_bordeaux_2025.csv"
    )

    # Affichage des 5 premières observations 
    print("\n>>> Aperçu des 5 premières observations :")
    dates_triees = sorted(manager.observations.keys())
    for date in dates_triees[:5]:
        manager.observations[date].afficher_details_jour()
    
    # Génération des alertes   
    print("\n>>> Génération des alertes...")
    manager.generer_alertes()

    # Affichage de toutes les alertes
    print("\n>>> Liste des alertes générées :")
    manager.afficher_alertes()

    # Annulation d'une alerte (test)
    if manager.alertes:
        id_a_annuler = manager.alertes[0].alert_id
        print(f"\n>>> Annulation de l'alerte #{id_a_annuler}...")
        manager.annuler_alerte(id_a_annuler)

        # Vérification : la liste doit contenir une alerte de moins
        print(f"    Alertes restantes : {len(manager.alertes)}")

        # Test avec un ID inexistant
        print("\n>>> Tentative d'annulation d'un ID inexistant (999)...")
        manager.annuler_alerte(999)

    # Histogramme de l'indice de risque quotidien
    print("\n>>> Génération de l'histogramme de risque...")
    manager.afficher_indice_risque_quotidien()

    # Statistiques globales
    print("\n>>> Calcul des statistiques globales :")
    stats = manager.calculer_statistiques()