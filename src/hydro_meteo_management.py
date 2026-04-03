#################################################
# Fichier hydro_meteo_management.py             #
# Classe "HydroMeteoManagement"                 #
#################################################
import csv
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from daily_observation import DailyObservation
from alert import Alert

def safe_float(valeur_chaine, valeur_defaut=0.0):
    """Tente de convertir une chaîne en float. Retourne valeur_defaut si échec."""
    try:
        return float(valeur_chaine)
    except ValueError:
        return valeur_defaut

class HydroMeteoManagement:
    def __init__(self):
        self.observations = {}               # dictionnaire {date: DailyObservation}
        self.alertes = []                    # liste des alertes
        self.indice_risque_quotidien = np.zeros(365, dtype=int)
        self.next_alert_id = 1

    def charger_donnees(self, hydro_file, meteo_file):
        """
        Lit les deux CSV, fusionne sur la date commune et construit
        un DailyObservation par ligne.

        Colonnes attendues
        ------------------
        hydro_file : date, water_level_m, delta_level_m,
                     alert_level_m, flood_level_m
        meteo_file : date, temp_min, temp_max, precip_mm, wind_gust_kmh
        """
        hydro_data = {}   # {date_str: dict}
        meteo_data = {}   # {date_str: dict}

        # --- lecture du fichier hydrologique ---
        try:
            with open(hydro_file, newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                for row in reader:
                    date_str = row["date"].strip()
                    hydro_data[date_str] = {
                        "water_level_m": safe_float(row["water_level_m"]),
                        "delta_level_m": safe_float(row["delta_level_m"]),
                        "alert_level_m": safe_float(row["alert_level_m"]),
                        "flood_level_m": safe_float(row["flood_level_m"]),
                    }
        except FileNotFoundError:
            print(f"[ERREUR] Fichier introuvable : {hydro_file}")
            return
        except KeyError as e:
            print(f"[ERREUR] Colonne manquante dans {hydro_file} : {e}")
            return

        # --- lecture du fichier météorologique ---
        try:
            with open(meteo_file, newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                for row in reader:
                    date_str = row["date"].strip()
                    meteo_data[date_str] = {
                        "temp_min"      : safe_float(row["temp_min"]),
                        "temp_max"      : safe_float(row["temp_max"]),
                        "precip_mm"     : safe_float(row["precip_mm"]),
                        "wind_gust_kmh" : safe_float(row["wind_gust_kmh"]),
                    }
        except FileNotFoundError:
            print(f"[ERREUR] Fichier introuvable : {meteo_file}")
            return
        except KeyError as e:
            print(f"[ERREUR] Colonne manquante dans {meteo_file} : {e}")
            return

        # --- fusion sur les dates communes ---
        dates_communes = sorted(set(hydro_data) & set(meteo_data))
        if not dates_communes:
            print("[AVERTISSEMENT] Aucune date commune entre les deux fichiers.")
            return

        for date_str in dates_communes:
            h = hydro_data[date_str]
            m = meteo_data[date_str]
            self.observations[date_str] = DailyObservation(
                date          = date_str,
                water_level_m = h["water_level_m"],
                delta_level_m = h["delta_level_m"],
                alert_level_m = h["alert_level_m"],
                flood_level_m = h["flood_level_m"],
                temp_min      = m["temp_min"],
                temp_max      = m["temp_max"],
                precip_mm     = m["precip_mm"],
                wind_gust_kmh = m["wind_gust_kmh"],
            )

        print(f"[INFO] {len(self.observations)} observations chargées.")

    def generer_alertes(self):
        """
        Parcourt les observations triées par date, calcule un score de risque
        et crée une alerte dès que ce score dépasse 0.

        Règles de scoring
        -----------------
        +2  si water_level_m >= flood_level_m   (crue)
        +1  si water_level_m >= alert_level_m   (vigilance)
        +1  si precip_mm     >= 1.0             (pluie significative)
        +1  si wind_gust_kmh >= 7.0             (vent fort)
        """
        self.alertes = []
        self.indice_risque_quotidien = np.zeros(365, dtype=int)

        for date_str in sorted(self.observations):
            obs = self.observations[date_str]

            # calcul du score
            score = 0
            raisons = []

            if obs.water_level_m >= obs.flood_level_m:
                score += 2
                raisons.append(
                    f"crue (niveau {obs.water_level_m:.2f} m "
                    f">= seuil {obs.flood_level_m:.2f} m)"
                )
            elif obs.water_level_m >= obs.alert_level_m:
                score += 1
                raisons.append(
                    f"vigilance (niveau {obs.water_level_m:.2f} m "
                    f">= seuil {obs.alert_level_m:.2f} m)"
                )

            if obs.precip_mm >= 1.0:
                score += 1
                raisons.append(f"pluie ({obs.precip_mm:.1f} mm)")

            if obs.wind_gust_kmh >= 7.0:
                score += 1
                raisons.append(f"vent ({obs.wind_gust_kmh:.1f} km/h)")

            # mise à jour de l'indice journalier (index = jour de l'année - 1)
            try:
                dt  = datetime.strptime(date_str, "%Y-%m-%d")
                idx = dt.timetuple().tm_yday - 1          # 0-based
                if 0 <= idx < 365:
                    self.indice_risque_quotidien[idx] = score
            except ValueError:
                pass   # format de date inattendu : on ignore

            # création d'une alerte si le score est positif
            if score > 0:
                # type principal de l'alerte
                if obs.water_level_m >= obs.flood_level_m:
                    alert_type = "CRUE"
                elif obs.water_level_m >= obs.alert_level_m:
                    alert_type = "VIGILANCE HYDROLOGIQUE"
                elif obs.wind_gust_kmh >= 7.0:
                    alert_type = "VENT"
                else:
                    alert_type = "METEO"

                message = "Risque détecté : " + ", ".join(raisons) + "."

                alerte = Alert(
                    alert_id   = self.next_alert_id,
                    date       = date_str,
                    alert_type = alert_type,
                    risk_score = score,
                    message    = message,
                )
                self.alertes.append(alerte)
                self.next_alert_id += 1

        print(f"[INFO] {len(self.alertes)} alerte(s) générée(s).")

    def annuler_alerte(self, alert_id):
        """Supprime l'alerte dont l'identifiant correspond à alert_id."""
        for i, alerte in enumerate(self.alertes):
            if alerte.alert_id == alert_id:
                self.alertes.pop(i)
                print(f"[INFO] Alerte #{alert_id} annulée.")
                return
        print(f"[AVERTISSEMENT] Aucune alerte trouvée avec l'ID {alert_id}.")

    def afficher_observations(self):
        """Affiche le détail de toutes les observations, triées par date."""
        if not self.observations:
            print("Aucune observation chargée.")
            return
        print(f"\n{'='*55}")
        print(f"  OBSERVATIONS ({len(self.observations)} jours)")
        print(f"{'='*55}")
        for date_str in sorted(self.observations):
            self.observations[date_str].afficher_details_jour()
        print(f"{'='*55}\n")

    def afficher_alertes(self):
        """Affiche la liste de toutes les alertes enregistrées."""
        if not self.alertes:
            print("Aucune alerte enregistrée.")
            return
        print(f"\n{'='*55}")
        print(f"  ALERTES ({len(self.alertes)} au total)")
        print(f"{'='*55}")
        for alerte in self.alertes:
            alerte.afficher_details_alerte()
            print("-" * 55)
        print()

    def afficher_indice_risque_quotidien(self):
        jours = np.arange(1, len(self.indice_risque_quotidien) + 1)
        risques = self.indice_risque_quotidien.tolist()
        fichier_sortie = "output/indice_risque_quotidien_bordeaux_2025.png"
        mois_labels = ["Jan", "Fev", "Mar", "Avr", "Mai", "Jun",
                       "Jul", "Aou", "Sep", "Oct", "Nov", "Dec"]
        mois_positions = []
        limites_mois = []
        jours_labels = np.arange(1, len(self.indice_risque_quotidien) + 1, 10)

        for mois in range(1, 13):
            debut_mois = datetime(2025, mois, 1)
            limites_mois.append(debut_mois.timetuple().tm_yday)
            if mois < 12:
                debut_mois_suivant = datetime(2025, mois + 1, 1)
                fin_mois = debut_mois_suivant.timetuple().tm_yday - 1
            else:
                fin_mois = len(self.indice_risque_quotidien)
            milieu_mois = (debut_mois.timetuple().tm_yday + fin_mois) / 2
            mois_positions.append(milieu_mois)

        figure, axe = plt.subplots(figsize=(30, 7))
        axe.bar(jours, risques)
        axe.set_title("Indice de risque quotidien - Bordeaux 2025")
        axe.set_xlabel("Jour de l'annee")
        axe.set_ylabel("Score de risque")
        axe.set_xlim(1, len(self.indice_risque_quotidien))
        axe.set_xticks(jours_labels)
        axe.set_xticklabels([str(jour) for jour in jours_labels], fontsize=8)

        for limite in limites_mois[1:]:
            axe.vlines(
                limite - 0.5,
                ymin=-0.13,
                ymax=1.0,
                transform=axe.get_xaxis_transform(),
                color="gray",
                linestyle="--",
                linewidth=0.6,
                alpha=0.6,
                clip_on=False,
            )

        for position, label in zip(mois_positions, mois_labels):
            axe.text(
                position,
                -0.1,
                label,
                transform=axe.get_xaxis_transform(),
                ha="center",
                va="top",
                fontsize=10,
            )

        figure.subplots_adjust(bottom=0.14, left=0.05, right=0.995, top=0.92)
        plt.savefig(fichier_sortie, bbox_inches="tight", pad_inches=0.1)
        plt.close()
        print(f"Histogramme sauvegarde dans : {fichier_sortie}")

    def calculer_statistiques(self):
        """
        Retourne un dictionnaire contenant :
          - moyenne et écart-type du niveau d'eau
          - précipitation totale
          - rafale maximale
          - température minimale absolue
          - température maximale absolue
          - nombre total d'alertes
        """
        if not self.observations:
            print("[AVERTISSEMENT] Aucune donnée disponible pour les statistiques.")
            return {}

        niveaux    = np.array([o.water_level_m for o in self.observations.values()])
        precips    = np.array([o.precip_mm      for o in self.observations.values()])
        rafales    = np.array([o.wind_gust_kmh  for o in self.observations.values()])
        temp_mins  = np.array([o.temp_min       for o in self.observations.values()])
        temp_maxs  = np.array([o.temp_max       for o in self.observations.values()])

        stats = {
            "niveau_eau_moyen_m"     : round(float(np.mean(niveaux)),   3),
            "niveau_eau_ecart_type_m": round(float(np.std(niveaux)),    3),
            "precipitation_totale_mm": round(float(np.sum(precips)),    1),
            "rafale_max_kmh"         : round(float(np.max(rafales)),    1),
            "temperature_min_abs_c"  : round(float(np.min(temp_mins)),  1),
            "temperature_max_abs_c"  : round(float(np.max(temp_maxs)),  1),
            "nombre_alertes"         : len(self.alertes),
        }

        # affichage structuré
        print("\n" + "="*50)
        print("  STATISTIQUES HYDRO-MÉTÉOROLOGIQUES")
        print("="*50)
        print(f"  Niveau d'eau moyen       : {stats['niveau_eau_moyen_m']:.3f} m")
        print(f"  Écart-type niveau d'eau  : {stats['niveau_eau_ecart_type_m']:.3f} m")
        print(f"  Précipitations totales   : {stats['precipitation_totale_mm']:.1f} mm")
        print(f"  Rafale maximale          : {stats['rafale_max_kmh']:.1f} km/h")
        print(f"  Température min absolue  : {stats['temperature_min_abs_c']:.1f} °C")
        print(f"  Température max absolue  : {stats['temperature_max_abs_c']:.1f} °C")
        print(f"  Nombre total d'alertes   : {stats['nombre_alertes']}")
        print("="*50 + "\n")

        return stats