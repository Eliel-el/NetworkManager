# NetworkManager - Gestionnaire Réseau Avancé

Application de gestion et monitoring réseau avec interface graphique moderne et CLI puissant.

## 🌟 Fonctionnalités

### Découverte Réseau Avancée
- **Scan multi-interface** : WiFi et Ethernet simultanément
- **Résolution de noms multi-méthodes** : DNS, SNMP, mDNS/Bonjour, NetBIOS
- **Identification automatique** : Routeurs, switches, ordinateurs, mobiles, imprimantes, NAS
- **Détection du fabricant** : Via base de données OUI (adresse MAC)
- **Support SNMP** : Interrogation des équipements réseau professionnels
- **Découverte mDNS** : Détection des services Bonjour (Apple, imprimantes)

### Gestion des Appareils
- **Blocage/Déblocage** : Contrôle d'accès Internet par appareil
- **Limitation de bande passante** : QoS par appareil
- **Statistiques détaillées** : Utilisation réseau en temps réel
- **Historique** : Suivi des connexions et activités

### Interface Utilisateur
- **Dashboard moderne** : Vue d'ensemble avec graphiques
- **Gestion des appareils** : Liste détaillée avec filtres
- **Architecture réseau** : Visualisation graphique
- **Rapports** : Génération de rapports PDF
- **Contrôles routeur** : Configuration SSH directe
- **Paramètres** : Personnalisation complète

### Interface en Ligne de Commande (CLI)
- Authentification sécurisée
- Commandes rapides pour scan, blocage, rapports
- Mode interactif complet

## 📋 Prérequis

### Système d'Exploitation
- **Windows** 10/11 (testé)
- Droits administrateur requis

### Python
- Python 3.8 ou supérieur

## 🚀 Installation

### 1. Cloner ou Télécharger

```bash
cd NetworkManager
```

### 2. Installer les Dépendances

#### Dépendances Obligatoires
```bash
pip install PyQt5 scapy psutil paramiko requests
```

#### Dépendances Optionnelles (Recommandées)
```bash
pip install pysnmp zeroconf netaddr
```

**Note** : Sans les dépendances optionnelles, certaines fonctionnalités seront limitées :
- Sans `pysnmp` : Pas d'interrogation SNMP des routeurs/switches
- Sans `zeroconf` : Pas de découverte mDNS/Bonjour
- Sans `netaddr` : Pas d'identification du fabricant via MAC

#### Installation Complète
```bash
pip install -r requirements.txt
```

## 🎯 Utilisation

### Lancement avec Interface Graphique

```bash
python main.py --gui
```

**Important** : Exécutez en tant qu'administrateur !

### Lancement en Mode CLI

```bash
python main.py
```

Vous serez invité à vous connecter. Utilisateurs par défaut :
- **Admin** : `admin` / `admin123`
- **Utilisateur** : `user` / `user123`

### Commandes CLI Rapides

```bash
# Scanner le réseau
python main.py scan

# Lister les appareils
python main.py devices

# Bloquer un appareil
python main.py block --mac AA:BB:CC:DD:EE:FF

# Débloquer un appareil
python main.py unblock --mac AA:BB:CC:DD:EE:FF
```

## 📖 Guide d'Utilisation

### Scanner le Réseau

1. Ouvrez l'application (GUI ou CLI)
2. Allez dans "Gestion des appareils" ou tapez `scan`
3. Cliquez sur "Lancer un nouveau scan"
4. Attendez 30-60 secondes (scan enrichi avec SNMP/mDNS)

Le scan va :
- ✅ Détecter tous les appareils actifs
- ✅ Résoudre les noms via DNS, SNMP, mDNS, NetBIOS
- ✅ Identifier le type d'appareil
- ✅ Détecter le fabricant
- ✅ Récupérer les informations SNMP si disponibles

### Gérer les Appareils

#### Bloquer un Appareil
1. Sélectionnez l'appareil dans la liste
2. Cliquez sur "..." → "Bloquer"
3. Confirmez l'action

#### Voir les Détails
1. Cliquez sur "..." à côté de l'appareil
2. Consultez toutes les informations :
   - Informations de base (IP, MAC, statut)
   - Informations enrichies (fabricant, type, méthode de résolution)
   - Données SNMP (si disponibles)
   - Services mDNS découverts

### Configuration SNMP

Pour interroger les routeurs et switches via SNMP :

1. Assurez-vous que SNMP est activé sur vos équipements
2. Community string par défaut : `public` (lecture seule)
3. Pour changer : Éditez `services/device_identifier.py`

```python
self.snmp_service = SNMPService(community='votre_community')
```

## 🔧 Configuration

### Fichiers de Configuration

- `config/constants.py` : Constantes globales
- `config/settings.json` : Paramètres utilisateur
- `data/devices_cache.json` : Cache des appareils
- `data/users.json` : Base de données utilisateurs

### Personnalisation

#### Thème
Modifiez `ui/theme.py` pour personnaliser les couleurs.

#### Timeouts
Ajustez les timeouts SNMP/mDNS dans les services respectifs.

## 🐛 Dépannage

### Aucun Appareil Trouvé

**Causes possibles** :
- ❌ Pas exécuté en tant qu'administrateur
- ❌ Pare-feu bloque Scapy
- ❌ Pas connecté au réseau

**Solutions** :
1. Exécutez en tant qu'administrateur
2. Désactivez temporairement le pare-feu
3. Vérifiez votre connexion réseau

### Noms Affichés comme "Inconnu"

**Normal pour certains appareils** qui ne répondent pas aux requêtes DNS/SNMP/mDNS.

Le type et le fabricant seront quand même détectés via l'adresse MAC.

### Scan Très Lent

**Normal** : Le scan enrichi peut prendre 30-60 secondes sur un réseau avec beaucoup d'appareils.

**Optimisation** : Les résultats sont mis en cache. Les scans suivants seront plus rapides.

### Erreur "Module not found"

**Cause** : Dépendances manquantes

**Solution** :
```bash
pip install -r requirements.txt
```

### Erreur SNMP/mDNS

**Cause** : Bibliothèques optionnelles non installées

**Solution** :
```bash
pip install pysnmp zeroconf netaddr
```

L'application fonctionnera sans ces bibliothèques, mais avec des fonctionnalités limitées.

## 📁 Structure du Projet

```
NetworkManager/
├── main.py                 # Point d'entrée
├── requirements.txt        # Dépendances
├── README.md              # Ce fichier
├── GUIDE_DEMARRAGE.md     # Guide rapide
│
├── cli/                   # Interface ligne de commande
│   ├── login_cli.py
│   ├── dashboard_cli.py
│   └── ...
│
├── ui/                    # Interface graphique
│   ├── dashboard.py       # Dashboard principal
│   ├── devices.py         # Gestion appareils
│   ├── device_details.py  # Détails appareil
│   └── ...
│
├── controllers/           # Logique métier
│   ├── device_manager.py  # Gestion appareils
│   ├── network_scan.py    # Scanner réseau
│   └── ...
│
├── services/              # Services
│   ├── snmp_service.py    # Service SNMP
│   ├── mdns_service.py    # Service mDNS
│   ├── device_identifier.py # Identification
│   └── ...
│
├── models/                # Modèles de données
│   ├── device.py          # Modèle appareil
│   └── ...
│
├── utils/                 # Utilitaires
│   ├── mac_vendor.py      # Lookup fabricant
│   ├── network_utils.py   # Utilitaires réseau
│   ├── error_handler.py   # Gestion erreurs
│   └── ...
│
├── config/                # Configuration
│   └── constants.py
│
└── data/                  # Données
    ├── devices_cache.json
    └── users.json
```

## 🔐 Sécurité

- **Authentification** : Système de login avec rôles
- **Audit** : Toutes les actions sont loguées
- **Privilèges** : Nécessite droits administrateur
- **SSH** : Connexions sécurisées aux routeurs

## 🤝 Contribution

Ce projet est développé dans le cadre d'un TFC (Travail de Fin de Cycle).

## 📝 Licence

Projet académique - Tous droits réservés

## 👤 Auteur

Eliel - TFC 2025

## 📞 Support

Pour toute question ou problème :
1. Consultez ce README
2. Consultez `GUIDE_DEMARRAGE.md`
3. Vérifiez les logs dans `logs/`

## 🎓 Remerciements

- Google Deepmind pour l'assistance au développement
- La communauté open-source pour les bibliothèques utilisées

---

**Version** : 2.0.0  
**Dernière mise à jour** : Décembre 2025
