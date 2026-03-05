import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")
API_URL = os.getenv("API_URL")


def extract_weather_data(city_name):
    # Extrait les données météo d'une ville
    params = {
        "appid": API_KEY,
        "q":city_name,
        "lang": "fr"
    }
    response = requests.get(API_URL,params=params)
    if response.status_code != 200:
        raise Exception(
            f"Erreur API pour {city_name} ({response.status_code}) : {response.text}"
        )
             
    return response.json()


def extract_multiple_cities(CITIES):
    all_weather_data = []
    for city in CITIES:
        print(f"🌤️  Extracting weather for {city}...")
        data = extract_weather_data(city)       
        all_weather_data.append(data)
   
    return all_weather_data    
    