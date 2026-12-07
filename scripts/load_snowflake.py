import os
from pathlib import Path
import tomllib
from dotenv import load_dotenv
import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

secrets_path = Path(".streamlit/secrets.toml")

if not secrets_path.exists():
    env_path = Path(".streamlit/.env")
    if not env_path.exists():
        raise FileNotFoundError(
            "Ni .streamlit/secrets.toml ni .env n'ont été trouvés. Crée un .env avec tes accès Snowflake."
        )

    load_dotenv(env_path)

    creds_env = {
        "account": os.environ["SNOWFLAKE_ACCOUNT"],
        "user": os.environ["SNOWFLAKE_USER"],
        "password": os.environ["SNOWFLAKE_PASSWORD"],
        "role": os.environ["SNOWFLAKE_ROLE"],
        "warehouse": os.environ["SNOWFLAKE_WAREHOUSE"],
        "database": os.environ["SNOWFLAKE_DATABASE"],
        "schema": os.environ["SNOWFLAKE_SCHEMA"],
    }

    secrets_path.parent.mkdir(parents=True, exist_ok=True)
    contenu_toml = "[connections.snowflake]\n" + "\n".join(
        f'{cle} = "{valeur}"' for cle, valeur in creds_env.items()
    ) + "\n"
    secrets_path.write_text(contenu_toml, encoding="utf-8")
    print("Fichier .streamlit/secrets.toml généré automatiquement depuis le .env.")

with open(secrets_path, "rb") as f:
    creds = tomllib.load(f)["connections"]["snowflake"]

conn = snowflake.connector.connect(**creds)

fichiers_tables = [
    ("PAYS", "data/03_gold/pays.csv"),
    ("REGLEMENTATIONS", "data/03_gold/reglementations.csv"),
    ("STATUS", "data/03_gold/status.csv"),
    ("CIRCUITS", "data/03_gold/circuits.csv"),
    ("PILOTES", "data/03_gold/pilotes.csv"),
    ("ECURIES", "data/03_gold/ecuries.csv"),
    ("SAISONS", "data/03_gold/saisons.csv"),
    ("GRAND_PRIX", "data/03_gold/grand_prix.csv"),
    ("RESULTATS_LAPS", "data/03_gold/resultats_laps.csv"),
]

try:
    for nom_table, chemin_csv in fichiers_tables:
        df = pd.read_csv(chemin_csv, keep_default_na=False)
        df = df.replace("", None)
        df.columns = [c.upper() for c in df.columns]

        if nom_table == "RESULTATS_LAPS" and "LAP_TIME" in df.columns:
            def normaliser_temps(val):
                '''Convertit les temps en min en heures pour Snowflake'''
                if pd.isna(val) or val is None:
                    return None
                s = str(val).strip()
                # Si format M:SS.fff ou MM:SS.fff (1 seul ':'), on ajoute '00:' devant
                if s.count(":") == 1:
                    return f"00:{s}"
                return s

            df["LAP_TIME"] = df["LAP_TIME"].apply(normaliser_temps)

        success, nchunks, nrows, _ = write_pandas(
            conn,
            df,
            table_name=nom_table,
            auto_create_table=False,
            overwrite=True,
        )
        print(f"Table {nom_table} chargée : {nrows} lignes.")

finally:
    conn.close()