import os
import sys
import requests
import sqlite3
import pandas as pd


def run_etl():
    print("🚀 Début du Pipeline Géo-Économique...")

    url = "https://worldfactbook.io/api/v1/countries/"
    countries_data = []

    try:
        response = requests.get(url)

        if response.status_code == 200:
            countries_data = response.json()

        else:
            print(f"⚠️ Problème ! (Code : {response.status_code})")
            sys.exit()

    except requests.exceptions.ConnectionError:
        print("❌ Erreur de connexion à l'API.")
        sys.exit()

    print(f"\n✅ Total des pays récupérés : {len(countries_data)}")

    return countries_data


def load_warehouse(countries_data):
    df_brut = pd.DataFrame(countries_data)

    df_clean = df_brut[['name', 'region', 'capital', 'population', 'gdp', 'gdpPerCapita']].copy()

    df_clean = df_clean.dropna(subset=['gdp', 'region'])
    df_clean = df_clean[df_clean['region'] != 'World']

    df_clean['population'] = pd.to_numeric(df_clean['population'])

    # TABLE 1 : dim_regions (La table de dimension)
    df_regions = pd.DataFrame(df_clean['region'].unique(), columns=['region_name'])
    df_regions['id_region'] = df_regions.index + 1

    print("--- TABLE 1 : DIM_REGIONS ---")
    print(df_regions.head())

    # TABLE 2 : fact_countries (La table de faits)
    df_fact = df_clean.merge(df_regions, left_on='region', right_on='region_name', how='left')

    df_fact = df_fact[['name', 'capital', 'population', 'gdp', 'gdpPerCapita', 'id_region']].copy()
    df_fact = df_fact.rename(columns={'name': 'country_name'})

    print("\n--- TABLE 2 : FACT_COUNTRIES ---")
    print(df_fact.head())

    # ==========================================
    # CHARGEMENT DANS LA BASE DE DONNÉES (LOAD)
    # ==========================================

    print("\n💾 Sauvegarde dans la base de données SQLite...")

    dossier_actuel = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(dossier_actuel, "world_demographics.db")

    conn = sqlite3.connect(db_path)

    df_regions.to_sql('dim_regions', conn, if_exists='replace', index=False)
    print("✅ Table 'dim_regions' insérée avec succès.")

    df_fact.to_sql('fact_countries', conn, if_exists='replace', index=False)
    print("✅ Table 'fact_countries' insérée avec succès.")

    conn.close()

    print("\n🎉 ETL TERMINÉ AVEC SUCCÈS ! La base 'world_demographics.db' est prête.")


if __name__ == "__main__":
    data_brute = run_etl()
    load_warehouse(data_brute)
