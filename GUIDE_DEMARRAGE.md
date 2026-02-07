# Guide de Démarrage Rapide - Découverte Réseau Améliorée

## 🚀 Lancement de l'Application

### Prérequis

1. **Exécuter en tant qu'Administrateur** (obligatoire sur Windows)
   - Clic droit sur `main.py` → "Exécuter en tant qu'administrateur"
   - Ou lancez votre terminal/PowerShell en mode administrateur

2. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

### Démarrage

```bash
python main.py
```

---

## 📡 Utilisation de la Découverte Réseau

### 1. Scanner le Réseau

1. Ouvrez l'application
2. Allez dans **"Gestion des appareils"**
3. Cliquez sur **"Lancer un nouveau scan"**

L'application va automatiquement :
- ✅ Détecter toutes vos interfaces réseau (WiFi + Ethernet)
- ✅ Scanner chaque réseau
- ✅ Identifier les appareils avec leurs vrais noms
- ✅ Détecter le type d'appareil (routeur, ordinateur, mobile, etc.)
- ✅ Afficher le fabricant de chaque appareil

### 2. Résultats Attendus

Vous verrez un tableau avec :

| Colonne | Information |
|---------|-------------|
| **Statut** | 🟢 En ligne / 🔴 Hors ligne |
| **Nom** | Nom réel de l'appareil |
| **IP** | Adresse IP |
| **MAC** | Adresse MAC |
| **Fabricant** | Constructeur (Apple, Cisco, HP, etc.) |
| **Type** | Type avec icône (🌐 Routeur, 💻 Ordinateur, etc.) |

### 3. Recherche

Utilisez la barre de recherche pour filtrer par :
- Nom d'hôte
- Adresse IP
- Adresse MAC
- Fabricant

---

## 🔍 Méthodes de Découverte

L'application utilise plusieurs méthodes pour identifier les appareils :

### Résolution de Noms
1. **DNS** : Résolution inverse classique
2. **SNMP** : Interrogation des équipements réseau
3. **mDNS** : Découverte Bonjour (Apple, imprimantes)
4. **NetBIOS** : Résolution Windows

### Identification du Type
- **SNMP** : Pour routeurs et switches
- **mDNS** : Pour appareils Apple et imprimantes
- **MAC OUI** : Via le fabricant
- **Heuristiques** : Analyse du hostname

---

## ⚙️ Configuration SNMP (Optionnel)

Par défaut, l'application utilise la community string **"public"** pour SNMP.

Pour les équipements avec une community string différente, vous pouvez modifier dans le code :

```python
# Dans services/device_identifier.py
self.snmp_service = SNMPService(community='votre_community_string')
```

---

## 🐛 Dépannage

### Problème : Aucun appareil trouvé

**Solution** :
- ✅ Vérifiez que vous exécutez en tant qu'administrateur
- ✅ Vérifiez que votre pare-feu n'bloque pas l'application
- ✅ Assurez-vous d'être connecté à un réseau

### Problème : Noms affichés comme "Inconnu"

**Raisons possibles** :
- L'appareil ne répond pas au DNS inverse
- L'appareil n'a pas SNMP activé
- L'appareil ne supporte pas mDNS
- Timeout trop court

**Solution** : C'est normal pour certains appareils. Le type et le fabricant seront quand même détectés.

### Problème : Scan très lent

**Solution** :
- Le scan enrichi peut prendre 30-60 secondes pour un réseau avec beaucoup d'appareils
- C'est normal car l'application interroge chaque appareil via SNMP et mDNS
- Les résultats sont mis en cache pour les scans suivants

---

## 📊 Exemples de Détection

### Routeur
```
🟢 Router-Home          192.168.1.1     00:1A:2B:3C:4D:5E    Cisco Systems   🌐 Routeur
```

### Ordinateur
```
🟢 Desktop-PC           192.168.1.20    08:00:27:AA:BB:CC    Intel Corp.     💻 Ordinateur
```

### Mobile
```
🟢 iPhone-John          192.168.1.15    3C:4D:5E:6F:70:81    Apple, Inc.     📱 Mobile
```

### Imprimante
```
🟢 HP-Printer-Office    192.168.1.50    D4:E5:F6:07:18:29    HP Inc.         🖨️ Imprimante
```

---

## 🎯 Conseils

> [!TIP]
> **Première utilisation** : Le premier scan peut être plus long car les caches sont vides. Les scans suivants seront plus rapides.

> [!TIP]
> **Routeurs et Switches** : Pour obtenir le maximum d'informations, assurez-vous que SNMP est activé avec la community string "public" en lecture.

> [!TIP]
> **Appareils Apple** : Les appareils Apple sont très bien détectés grâce à mDNS/Bonjour.

---

## ✅ C'est tout !

L'application est maintenant prête à découvrir tous les appareils de votre réseau avec leurs informations complètes ! 🎉
