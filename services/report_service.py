import csv
import datetime
import os
from config.constants import STATUS_ONLINE

class ReportService:
    def __init__(self, device_manager):
        self.device_manager = device_manager

    def generate_csv(self, filepath):
        devices = self.device_manager.get_all_devices()
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['IP', 'MAC', 'Nom', 'Status', 'Bloqué', 'Dernière Activité']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                writer.writeheader()
                for dev in devices:
                    writer.writerow({
                        'IP': dev.ip,
                        'MAC': dev.mac,
                        'Nom': dev.hostname,
                        'Status': dev.status,
                        'Bloqué': 'Oui' if dev.blocked else 'Non',
                        'Dernière Activité': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") # Mock for now
                    })
            return True, "Rapport CSV généré avec succès."
        except Exception as e:
            return False, str(e)

    def generate_html(self, filepath):
        devices = self.device_manager.get_all_devices()
        now = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        
        # Simple HTML Template
        html = f"""
        <!DOCTYPE html>
        <html lang="fr">
        <head>
            <meta charset="UTF-8">
            <title>Rapport Réseau - NetworkManager</title>
            <style>
                body {{ font-family: 'Segoe UI', sans-serif; background-color: #f8f9fa; color: #333; padding: 40px; }}
                h1 {{ color: #135bec; }}
                .header {{ margin-bottom: 30px; border-bottom: 2px solid #dee2e6; padding-bottom: 10px; }}
                table {{ width: 100%; border-collapse: collapse; background: white; box-shadow: 0 2px 5px rgba(0,0,0,0.1); border-radius: 8px; overflow: hidden; }}
                th, td {{ padding: 12px 15px; text-align: left; border-bottom: 1px solid #eee; }}
                th {{ background-color: #135bec; color: white; }}
                tr:hover {{ background-color: #f1f1f1; }}
                .status-online {{ color: #22c55e; font-weight: bold; }}
                .status-offline {{ color: #ef4444; font-weight: bold; }}
                .footer {{ margin-top: 40px; font-size: 12px; color: #666; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Rapport d'État du Réseau</h1>
                <p>Généré le: <strong>{now}</strong></p>
                <p>Nombre d'appareils: <strong>{len(devices)}</strong></p>
            </div>
            
            <table>
                <thead>
                    <tr>
                        <th>Adresse IP</th>
                        <th>Adresse MAC</th>
                        <th>Nom d'Hôte</th>
                        <th>Statut</th>
                        <th>Bloqué</th>
                    </tr>
                </thead>
                <tbody>
        """
        
        for dev in devices:
            status_class = "status-online" if dev.status.lower() == STATUS_ONLINE else "status-offline"
            blocked = "OUI" if dev.blocked else "Non"
            html += f"""
                <tr>
                    <td>{dev.ip}</td>
                    <td>{dev.mac}</td>
                    <td>{dev.hostname}</td>
                    <td class="{status_class}">{dev.status}</td>
                    <td>{blocked}</td>
                </tr>
            """
            
        html += """
                </tbody>
            </table>
            <div class="footer">
                Généré par NetworkManager Admin
            </div>
        </body>
        </html>
        """
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html)
            return True, "Rapport HTML généré avec succès."
        except Exception as e:
            return False, str(e)
