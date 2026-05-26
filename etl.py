"""
ETL Data Processing Pipeline using Python and SQL
Enhanced Version with Logging, Exception Handling, and Data Cleaning
"""

import requests
import pandas as pd
import logging
from sqlalchemy import create_engine

# ---------------- LOGGING CONFIGURATION ---------------- #

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# ---------------- EXTRACT FUNCTION ---------------- #

def extract() -> dict:
    """
    Extracts university data from public REST API
    """

    API_URL = "http://universities.hipolabs.com/search?country=United+States"

    try:
        logging.info("Fetching data from API...")

        response = requests.get(API_URL)

        if response.status_code == 200:
            logging.info("Data fetched successfully")
            return response.json()

        else:
            logging.error(f"API request failed with status code {response.status_code}")
            return []

    except Exception as e:
        logging.error(f"Error during API extraction: {e}")
        return []

# ---------------- TRANSFORM FUNCTION ---------------- #

def transform(data: dict) -> pd.DataFrame:
    """
    Transforms and cleans the extracted dataset
    """

    try:
        logging.info("Starting data transformation...")

        df = pd.DataFrame(data)

        logging.info(f"Total universities received: {len(df)}")

        # Filter California universities
        df = df[df["name"].str.contains("California", case=False, na=False)]

        logging.info(f"Filtered California universities: {len(df)}")

        # Convert list columns into strings FIRST
        df['domains'] = df['domains'].apply(lambda x: ', '.join(x))
        df['web_pages'] = df['web_pages'].apply(lambda x: ', '.join(x))

        # Remove duplicates
        df.drop_duplicates(inplace=True)

        # Remove null values
        df.dropna(inplace=True)

        # Reset index
        df.reset_index(drop=True, inplace=True)

        logging.info("Data transformation completed successfully")

        return df[["name", "country", "domains", "web_pages"]]

    except Exception as e:
        logging.error(f"Error during transformation: {e}")
        return pd.DataFrame()

# ---------------- LOAD FUNCTION ---------------- #

def load(df: pd.DataFrame) -> None:
    """
    Loads transformed data into SQLite database
    """

    try:
        logging.info("Loading data into SQLite database...")

        engine = create_engine('sqlite:///university_data.db')

        df.to_sql(
            name='california_universities',
            con=engine,
            if_exists='replace',
            index=False
        )

        logging.info("Data loaded successfully into database")

    except Exception as e:
        logging.error(f"Error during database loading: {e}")

# ---------------- MAIN ETL PIPELINE ---------------- #

def run_pipeline():

    logging.info("ETL Pipeline Started")

    data = extract()

    if data:
        transformed_df = transform(data)

        if not transformed_df.empty:
            load(transformed_df)
        else:
            logging.warning("No transformed data available")

    else:
        logging.warning("No data extracted from API")

    logging.info("ETL Pipeline Completed")

# ---------------- EXECUTE PIPELINE ---------------- #

if __name__ == "__main__":
    run_pipeline()
