import pandas as pd
from datetime import datetime, timezone




#  fct : Catégoriser la température 
def categorize_temperature(temp_celsius):
    # Définit la sensation selon la température en °C 
    if temp_celsius < 0:
        return "Glacial"
    elif temp_celsius < 10:
        return "Froid"
    elif temp_celsius < 20:
        return "Frais"
    elif temp_celsius < 30:
        return "Agréable"
    else:
        return "Très Chaud"
    


# FONCTION PRINCIPALE
def transform_data(data):
    print("--- Démarrage de la transformation des données ---")
    liste = []      
    for line in data:    
    
        #  Création du JSON final (Cleaned)
        sunrise = datetime.fromtimestamp(line["sys"]["sunrise"], tz=timezone.utc)
        sunset = datetime.fromtimestamp(line["sys"]["sunset"], tz=timezone.utc)
        try:
            cleaned_data = {    
            "ville" : line["name"],
            "temperature_c" : round(line["main"]["temp"] -273.15,1),
            "temp_categorie" : categorize_temperature(round( line["main"]["temp"] -273.15,1)),
            "ciel" : line["weather"][0]["description"],
            "visibilité_km" : round(line.get("visibility",0)/1000),
            "humidité_%" : line["main"]["humidity"],
            "pression_hPa" : line["main"]["pressure"],
            "ressenti_c" :round( line["main"]["feels_like"] -273.15,1),
            "vitesse_vent_kmh" : round(line["wind"]["speed"] * 3.6,1),
            "lever_sol" : sunrise.strftime("%H:%M"),         
            "coucher_sol" : sunset.strftime("%H:%M"),
            "duree_ensoleillement" : str(sunset - sunrise),  
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
            }
            
        except KeyError as e:
            print(f" Erreur transformation {line.get('name', 'inconnu')}: {e}")
            continue 
    
        liste.append(cleaned_data)    
    
    df = pd.DataFrame(liste)
    #  Normalisation des conditions météo
    mapping = {
        "ciel dégagé": "Dégagé",
        "peu nuageux": "Nuageux",
        "nuageux": "Nuageux",
        "couvert": "Nuageux",
        "partiellement nuageux" : "Nuageux",
        "pluie légère": "Pluie",
        "pluie modérée": "Pluie",
        "pluie forte": "Pluie",
        "légère pluie" : "Pluie",
        "orage": "Orage",
        "neige": "Neige",
        "brouillard": "Brouillard",
        "chutes de neige" : "Neige",
        "légères chutes de neige":"Neige",
        "bruine":"Pluie",
        "brume": "brume", 
        "averses de pluie": "Pluie",
        "légères chutes de neige": "Neige",
        "bruine légère": "Pluie"
    }
    
    df["ciel"] = df["ciel"].map(mapping)
    print("✅ Données transformées avec succès !")

    return(df)
   
   



