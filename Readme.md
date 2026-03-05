# 🌦️ Weather ETL Pipeline

## 📌 Description

Ce projet met en œuvre un pipeline ETL (Extract, Transform, Load) permettant de :

- Collecter des données météorologiques depuis l'API OpenWeatherMap
- Transformer et nettoyer les données brutes
- Stocker les données dans une base de données MySQL
- Visualiser les résultats via une application web interactive avec Streamlit

L’objectif est de démontrer un flux complet de traitement des données, de la collecte à la visualisation.

---

## 🏗️ Architecture du projet

Le pipeline est structuré en plusieurs étapes :

- **Extract** : récupération des données météo au format JSON via  l'API OpenWeatherMap
- **Transform** : nettoyage, conversion des unités et enrichissement des données
- **Load** : stockage des données transformées dans une base MySQL
- **Visualize** : affichage des résultats sous forme de graphiques interactifs

## ⚙️ Prérequis

- Python 3.8 ou plus
- MySQL installé et configuré
- Connexion Internet (pour l’API météo)

## Installer les dépendances

pip install -r requirements.txt

## Variables d'environnement (obligatoire)

Le fichier `.env` est deja present dans le projet (versionne sur GitHub).
Avant de lancer le pipeline, ouvrez ce fichier et remplacez les valeurs par vos propres informations :

```env
API_KEY=your_openweathermap_api_key
API_URL=https://api.openweathermap.org/data/2.5/weather

MYSQL_HOST=localhost
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_PORT=3306
MYSQL_DATABASE=weather_db   à créer
```

Sans ces variables, l'extraction depuis l'API meteo et la connexion MySQL ne fonctionneront pas.

## 🚀 Lancer le pipeline ETL

python main.py
