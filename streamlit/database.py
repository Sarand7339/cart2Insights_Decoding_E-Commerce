
import os
import mysql.connector
from dotenv import load_dotenv
import pandas as pd
import streamlit as st

# Load database credentials
load_dotenv()

# Connect to MySQL
def get_connection():

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    return connection

# Run a query and return a DataFrame (cached for 10 minutes)
@st.cache_data(ttl=600, show_spinner="Running query...")
def fetch_data(query: str) -> pd.DataFrame:
    connection = None
    try:
        connection = get_connection()
        return pd.read_sql_query(query, connection)
    finally:
        if connection is not None and connection.is_connected():
            connection.close()