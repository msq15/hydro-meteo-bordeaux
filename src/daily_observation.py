#############################################
# Fichier daily_observation.py              #
# Classe "DailyObservation"                 #
#############################################
class DailyObservation:
    def __init__(
        self,
        date,
        water_level_m,
        delta_level_m,
        alert_level_m,
        flood_level_m,
        temp_min,
        temp_max,
        precip_mm,
        wind_gust_kmh,
    ):
        self.date          = date
        self.water_level_m = water_level_m   # niveau d'eau mesuré (m)
        self.delta_level_m = delta_level_m   # variation par rapport au jour précédent (m)
        self.alert_level_m = alert_level_m   # seuil d'alerte (m)
        self.flood_level_m = flood_level_m   # seuil de crue (m)
        self.temp_min      = temp_min        # température minimale (°C)
        self.temp_max      = temp_max        # température maximale (°C)
        self.precip_mm     = precip_mm       # précipitations (mm)
        self.wind_gust_kmh = wind_gust_kmh   # rafale de vent (km/h)

    def afficher_details_jour(self):
        print(f"--- Observation du {self.date} ---")
        print(f"  Niveau d'eau   : {self.water_level_m:.2f} m  "
              f"(delta : {self.delta_level_m:+.2f} m | "
              f"alerte : {self.alert_level_m:.2f} m | "
              f"crue : {self.flood_level_m:.2f} m)")
        print(f"  Températures   : min {self.temp_min:.1f} °C / max {self.temp_max:.1f} °C")
        print(f"  Précipitations : {self.precip_mm:.1f} mm")
        print(f"  Rafale de vent : {self.wind_gust_kmh:.1f} km/h")