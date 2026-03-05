import sys
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv
import plotly.express as px

sys.path.append(os.path.abspath(".."))  # Pour chercher depuis la racine
from main import run_pipeline



#  Configuration
load_dotenv()
st.set_page_config(page_title="Météo Analyse", page_icon="🌤️", layout="wide")

#  Connexion MySql
def get_data_from_mysql():
    HOST = os.getenv("MYSQL_HOST")
    USER = os.getenv("MYSQL_USER")
    PASS = os.getenv("MYSQL_PASSWORD")
    PORT = os.getenv("MYSQL_PORT")
    DB = os.getenv("MYSQL_DATABASE")
    
    # Chaîne de connexion sécurisée
    db_connection_str = f"mysql+pymysql://{USER}:{PASS}@{HOST}:{PORT}/{DB}" 
    
    try:
        engine = create_engine(db_connection_str)
        with engine.connect() as connection:
            df = pd.read_sql("SELECT * FROM weather", connection) 
        return df
    except Exception as e:
        st.error(f"Erreur SQL : {e}")
        return pd.DataFrame()


#====   Barre Latérale & FILTRES  ===========
st.sidebar.image("https://assets.zabbix.com/img/brands/openweather.jpg", width=250)
st.sidebar.space()

if st.sidebar.button("🔄 Lancer la pipeline "):
    with st.spinner("Pipeline en cours..."):
        df_new = run_pipeline()
    st.success("✅ Pipeline exécutée avec succès !")  
st.sidebar.title("Filtres")


df = get_data_from_mysql()

if not df.empty:
    
    # --- SECURITÉ POUR LES NOMS DE COLONNES  ---
    # On cherche le bon nom pour la colonne Humidité
    col_hum = "humidite_pct" # Par défaut
    if "humidité_%" in df.columns: col_hum = "humidité_%"
    elif "humidity" in df.columns: col_hum = "humidity"
    
    # On cherche le bon nom pour la colonne Température
    col_temp = "temperature_c"
    if "temperature" in df.columns: col_temp = "temperature"

    # Filtre Ville
    villes_dispo = df["ville"].unique()
    choix_villes = st.sidebar.multiselect("Choisir les villes", villes_dispo, default=villes_dispo)
    df_filtered = df[df["ville"].isin(choix_villes)]
    
    
#====   Page Principal  ===========    
   
    st.title("🌤️ Dashboard Météo ")
    st.markdown("---")

    # =========================================================
    #            GRAPHIQUE 1 :    LES 6 KPIs
    # =========================================================
    st.subheader("📊 Statistiques Globales")
    
    # On crée 6 colonnes pour les 6 indicateurs 
    k1, k2, k3, k4, k5, k6 = st.columns(6)   
    
    # Calculs 
    nb_villes = len(df_filtered)
    temp_min = df_filtered[col_temp].min()
    temp_max = df_filtered[col_temp].max()
    vent_max = df_filtered["vitesse_vent_kmh"].max()
    hum_moy = df_filtered[col_hum].mean()
    press_moy = df_filtered["pression_hPa"].mean()

    # Affichage
    k1.metric("Villes", f"{nb_villes}")
    k2.metric("Temp. Min", f"{temp_min:.1f} °C")
    k3.metric("Temp. Max", f"{temp_max:.1f} °C")
    k4.metric("Vent Max", f"{vent_max} km/h")
    k5.metric("Humidité Moy.", f"{hum_moy:.0f} %")
    k6.metric("Pression Moy.", f"{press_moy:.0f} hPa")

    st.markdown("---")
    st.space("small")


    # Nettoyage des colonnes numériques
    cols_num = ['temperature_c', 'humidité_%', 'visibilité_km', 'duree_ensoleillement', 'vitesse_vent_kmh']
    for col in cols_num:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    
    col_temp, col_hum = st.columns(2)
    
    with col_temp:
    # =========================================================    
    #         GRAPHIQUE 2 : TEMPÉRATURE PAR VILLE 
    # =========================================================

        st.subheader("🌡️ Température par ville")
        fig_temp= px.bar(
            df, 
            x='ville', 
            y='temperature_c', 
            color='temperature_c',
            color_continuous_scale='Oranges',
            template="plotly_white",
        )
        
        st.plotly_chart(fig_temp, use_container_width=True)
        st.space(size="large")

    with col_hum:
        
    # =========================================================
    #       GRAPHIQUE 3 :  HUMIDITÉ PAR VILLE     
    # =========================================================
        st.subheader("📊 Humidité par ville")
        fig_hum = px.bar(
            df, 
            x='ville', 
            y='humidité_%', 
            labels={'humidité_%': 'Humidité (%)', 'ville': 'Ville'},
            color='humidité_%',
            range_y=[0,100],
            color_continuous_scale='Blues',
            template="plotly_white"
        )
        
        # Correction et mise en noir de l'écriture
        fig_hum.update_layout(
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(color="black"),
            xaxis=dict(tickfont=dict(color="black"), title_font=dict(color="black")),
            yaxis=dict(tickfont=dict(color="black"), title_font=dict(color="black"))
        )
        st.plotly_chart(fig_hum, use_container_width=True)
        st.space(size="medium")
   
    # =========================================================   
    #          GRAPHIQUE 4 :  PRESSION PAR VILLE
    # =========================================================

    st.subheader("🎈 Pression Atmosphérique par Ville")
    fig_press = px.bar(    
        df, 
        x="ville", 
        y="pression_hPa",
        color="pression_hPa",
        color_continuous_scale="Blues",
        text="pression_hPa",
        range_y=[950, 1030] # Zoom pour voir les différences
    )
    st.plotly_chart(fig_press, use_container_width=True)   
    st.space(size="medium")    




    # =========================================================
    #               ANALYSE SOLAIRE
    # =========================================================
    st.subheader("☀️ Analyses Solaires ")   

    df_solar = df_filtered.copy()

    # --- FONCTION DE CONVERSION ---
    def clean_time_to_hours(val):
        s = str(val)
        if "days" in s:
            s = s.split(" ")[-1]
        try:
            parts = s.split(":")
            h = int(parts[0])
            m = int(parts[1])
            return h + (m/60) # Retourne des heures décimales (ex: 10.5)
        except:
            return 0

    # --- CALCULS ---
    #  Durée en HEURES (Modification ici : on ne multiplie plus par 60)
    df_solar["duree_heures"] = df_solar["duree_ensoleillement"].apply(clean_time_to_hours)

    #  Lever et Coucher (reste pareil)
    df_solar["Jour"] = df_solar["duree_ensoleillement"].apply(clean_time_to_hours)
    df_solar["Nuit"] = 24 - df_solar["Jour"]

    col_sun1, col_sun2 = st.columns(2)  
    
    # =========================================================
    #       GRAPHIQUE 5 : DURÉE D'ENSOLEILLEMENT (En Heures) 
    # =========================================================

    with col_sun1:
        st.markdown("#### ⏳ Durée d'ensoleillement (Heures)")
        fig_sun = px.bar(
            df_solar,
            x="ville",
            y="duree_heures", # Nouvelle variable
            color="duree_heures",
            color_continuous_scale="Oranges",
            text_auto=".1f", # Affiche 1 chiffre après la virgule (ex: 10.2 h)
            labels={"duree_heures": "Durée (h)"},
            range_y=(2,12)
        )
        st.plotly_chart(fig_sun, use_container_width=True)

    # =========================================================
    #          GRAPHIQUE 6 :        Jour vs Nuit 
    # =========================================================

    with col_sun2:
        st.markdown("#### ☀️ Jour vs 🌙 Nuit (Heures)")
        df_melted = df_solar.melt(
            id_vars=["ville"], 
            value_vars=["Jour", "Nuit"],
            var_name="Type", 
            value_name="Heure"
        )
            
        fig_cycle = px.bar(
            df_melted,
            x="Heure",
            y="ville",
            color="Type",
            barmode="group",            
            orientation='h',
            color_discrete_map={"Jour": "#FFD700", "Nuit": "#191970"},
            labels={"Heure": "Durée (h)"}
        )
        fig_cycle.update_xaxes(range=[0, 15.5], dtick=3)
        st.plotly_chart(fig_cycle, use_container_width=True)
        st.space(size="medium")    

    # ========================================================= 
    #       GRAPHIQUE 7 :  VITESSE DU VENT PAR VILLE 
    # =========================================================

    st.subheader("💨 Vitesse du vent par ville")
    fig_vit = px.line(
    df,
    x="ville",
    y="vitesse_vent_kmh",
    labels={
        "vitesse_vent_kmh": "Vitesse (km/h)",
        "ville": "Ville"
    },
    template="plotly_white",
    )

    st.plotly_chart(fig_vit, use_container_width=True)
    st.space("small")
    
    # ========================================================= 
    #        GRAPHIQUE 8 :   TEMPÉRATURE VS HUMIDITÉ 
    # ========================================================= 

    st.subheader("📈 Relation Température vs Humidité")
    fig_scatter = px.scatter(
        df, 
        x='temperature_c', 
        y='humidité_%', 
        color='ville',
        range_y=[0, 100], 
        size='pression_hPa', 
        hover_name='ville',
        labels={
            'temperature_c': 'Température (°C)', 
            'humidité_%': 'Humidité (%)'
        },
        template="plotly_white"
    )
    
    # Mise en noir de l'écriture (axes, légende, titre)
    fig_scatter.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(color="black"),
        xaxis=dict(
            gridcolor='#f0f0f0', 
            tickfont=dict(color="black"), 
            title_font=dict(color="black")
        ),
        yaxis=dict(
            gridcolor='#f0f0f0', 
            tickfont=dict(color="black"), 
            title_font=dict(color="black")
        ),
        legend=dict(font=dict(color="black"))
    )
    st.plotly_chart(fig_scatter, use_container_width=True)
    st.space("medium")


    # ========================================================= 
    #    GRAPHIQUE 9 : TABLEAU DES STATISTIQUES (Toute la table)
    # ========================================================= 

    st.subheader("📋 Données Détaillées (Tableau)")
    st.dataframe(df_filtered,use_container_width=True)
    st.space(size="large")  

else:
    st.warning("Aucune donnée. Vérifiez que la base de données est remplie (load.py).")



    
