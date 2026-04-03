#############################################
# Fichier alert.py                          #
# Classe "Alert"                            #
#############################################
class Alert:
    def __init__(self, alert_id, date, alert_type, risk_score, message):
        self.alert_id   = alert_id 
        self.date       = date
        self.alert_type = alert_type
        self.risk_score = risk_score
        self.message    = message

    def afficher_details_alerte(self):
        print(f"[Alerte #{self.alert_id}]")
        print(f"  Date       : {self.date}")
        print(f"  Type       : {self.alert_type}")
        print(f"  Score      : {self.risk_score}")
        print(f"  Message    : {self.message}")
