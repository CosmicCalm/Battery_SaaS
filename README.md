# ⚡ BatterySim — SaaS Simulateur Batterie Domestique

Application SaaS multi-utilisateurs pour simuler et analyser le comportement
d'une batterie domestique heure par heure, selon les données de consommation
d'un client.

---

## Architecture du projet

```
battery_saas/
│
├── app.py                      ← Point d'entrée principal + routeur + auth gate
├── requirements.txt
├── README.md
│
├── data/                       ← Créé automatiquement au premier lancement
│   └── battery_saas.db         ← Base de données SQLite
│
├── database/
│   ├── __init__.py
│   ├── db.py                   ← Connexion SQLite + création des tables
│   └── models.py               ← CRUD users et simulations
│
├── auth/
│   ├── __init__.py
│   └── auth.py                 ← Hachage bcrypt, vérification, session state
│
├── logic/
│   ├── __init__.py
│   ├── simulator.py            ← Logique pure : is_heure_creuse, simulate, metrics
│   └── utils.py                ← Parsing fichiers, export CSV/Excel, formatage
│
├── pages/
│   ├── __init__.py
│   ├── home.py                 ← Page d'accueil utilisateur
│   ├── analyse.py              ← Page d'analyse et simulation
│   └── dashboard.py            ← Page historique des simulations
│
└── components/
    ├── __init__.py
    └── ui.py                   ← Composants UI réutilisables (sidebar, styles, tables)
```

---

## Installation et lancement

### 1. Prérequis
- Python 3.10 ou supérieur

### 2. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 3. Lancer l'application
```bash
streamlit run app.py
```

L'application s'ouvre sur `http://localhost:8501`.
La base de données SQLite est créée automatiquement dans `data/battery_saas.db`.

---

## Fonctionnalités

### Authentification
- Inscription avec email, nom d'utilisateur et mot de passe
- Mot de passe haché avec bcrypt (jamais stocké en clair)
- Connexion avec email + mot de passe
- Session gérée via `st.session_state`
- Déconnexion complète (effacement de la session)

### Page d'accueil
- Accueil personnalisé avec le nom de l'utilisateur
- Métriques rapides : nombre de simulations, dernière simulation
- Accès rapide aux deux fonctionnalités principales
- Aperçu des 5 dernières simulations

### Page d'analyse
- Upload fichier CSV ou Excel (séparateur auto-détecté)
- Données exemple intégrées
- Configuration des paramètres batterie : souscrite, capacité, charge, décharge, SOC initial
- Configuration de plusieurs plages heures creuses (EDF standard, Tempo, custom)
- Tableau de résumé : besoins totaux, conso réseau, énergie déchargée, SOC max, dépassements
- Tableau par jour : besoins creuse (vert) vs pleine (rouge)
- Tableau horaire complet avec couleurs par état
- Sauvegarde de la simulation avec un nom personnalisé
- Export CSV et Excel

### Page historique (dashboard)
- Liste de toutes les simulations de l'utilisateur (plus récentes en premier)
- Métriques globales cumulées
- Détail de chaque simulation (dépliable)
- Tableau complet avec données brutes
- Téléchargement CSV et Excel par simulation
- Suppression individuelle

---

## Base de données

### Table `users`
| Colonne    | Type    | Description                    |
|------------|---------|--------------------------------|
| id         | INTEGER | Clé primaire auto              |
| email      | TEXT    | Email unique (lowercase)       |
| username   | TEXT    | Nom d'utilisateur unique       |
| password   | TEXT    | Hash bcrypt                    |
| created_at | TEXT    | Date de création               |

### Table `simulations`
| Colonne        | Type    | Description                          |
|----------------|---------|--------------------------------------|
| id             | INTEGER | Clé primaire auto                    |
| user_id        | INTEGER | Référence vers users.id              |
| name           | TEXT    | Nom donné par l'utilisateur          |
| p_sous         | REAL    | Puissance souscrite (kW)             |
| p_batt         | REAL    | Capacité batterie (kWh)              |
| p_charge       | REAL    | Puissance de charge (kW)             |
| p_dech         | REAL    | Puissance de décharge (kW)           |
| plages         | TEXT    | JSON des plages heures creuses       |
| soc_init       | REAL    | SOC initial (kWh)                    |
| nb_lignes      | INTEGER | Nombre de lignes de données          |
| total_besoins  | REAL    | Besoins totaux (kWh)                 |
| total_discharge| REAL    | Énergie déchargée totale (kWh)       |
| heures_dep     | INTEGER | Heures de dépassement                |
| heures_couv    | INTEGER | Heures de dépassement couvertes      |
| result_csv     | TEXT    | Résultat complet sérialisé en CSV    |
| created_at     | TEXT    | Date de la simulation                |
