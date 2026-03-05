import os
import subprocess
import sys
from ETL.extract import extract_multiple_cities
from ETL.transform import transform_data
from ETL.load import load
    
    
def launch_streamlit():
    # """Lance le dashboard Streamlit"""
    try:
        # Se déplacer dans le répertoire streamlit
        os.chdir('streamlit')        
        # Lancer streamlit
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', 'app.py'])
        return True
    except Exception as e:
        print(f"Erreur lors du lancement du dashboard: {e}")
        return False  


def run_pipeline():
    CITIES = [
        "Casablanca",
        "Dakhla",
        "Ifrane",
        "Essaouira",
        "Smara",
        "Tangier",
        "Oujda",
        "Bouarfa",
        "Beni mellal",
        "Midelt"
    ]

    print(" Starting Weather ETL Pipeline")
    raw_data = extract_multiple_cities(CITIES)
    df = transform_data(raw_data)
    load(df)
    launch_streamlit()
           

if __name__ == "__main__":
    run_pipeline()

    
    
    
