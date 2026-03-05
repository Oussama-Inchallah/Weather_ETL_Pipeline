import os
from sqlalchemy import create_engine
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

HOST= os.getenv("MYSQL_HOST")
USER=os.getenv("MYSQL_USER")
PORT=os.getenv("MYSQL_PORT")
PASS=os.getenv("MYSQL_PASSWORD")
DB=os.getenv("MYSQL_DATABASE")


def load(df: pd.DataFrame):  
    try:
        engine = create_engine(
            f"mysql+pymysql://{USER}:{PASS}@{HOST}:{PORT}/{DB}"
        )
        print("MySQL engine created ✅")
    except Exception as e:
        print("❌ Error creating engine:", e)

    try:    
        df.to_sql(
            name="weather",
            con=engine,
            if_exists="replace",   
            index=False
        )
        print(f"Chargement réussi de {len(df)} enregistrements ✅")    
    except Exception as e:
        print("Load Failed !" ,e)
    
    return 




