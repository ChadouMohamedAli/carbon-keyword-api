import mysql.connector
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from typing import List
import pandas as pd
import os
from dotenv import load_dotenv
import uvicorn

# Load environment variables from .env file
load_dotenv()

app = FastAPI()

# Configuration from environment variables
DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME"),
}

# Dependency to get a fresh database connection for each request
def get_db_connection():
    connection = None
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        yield connection
    finally:
        if connection and connection.is_connected():
            connection.close()  # Ensure connection is always closed

class SearchRequest(BaseModel):
    keywords: List[str]

@app.post("/search")
def search_keywords_post(request: SearchRequest, db=Depends(get_db_connection)):

    keywords = [term.lower() for term in request.keywords]

    # 1. Build the parameterized query safely.
    # This uses multiple LIKE conditions with % wildcards.
    table_name = os.getenv("TABLE_NAME")  # Consider making this an env var too!
    #query = f"SELECT * FROM {table_name} WHERE "

    # Create a list of conditions: `KeyBert LIKE %s` for each keyword
    conditions = []
    params = []
    # For each keyword, we want it to check multiple columns
    for keyword in keywords:
        # group OR conditions for this keyword across all target columns
        keyword_conditions = []
        for col in ["k.KeyBert", "k.Code_de_la_catégorie", "k.Nom_base_français", "k.Nom_attribut_français", "k.Tags_français", "ced.scope"]:  # replace with your actual col names
            keyword_conditions.append(f"LOWER({col}) LIKE %s")
            params.append(f"%{keyword}%")
        # Wrap them in parentheses and require all keywords (AND)
        conditions.append("(" + " OR ".join(keyword_conditions) + ")")

    # Final query with AND between keywords
    query = f"SELECT k.*, ced.scope  FROM {table_name} k left join co2__emission_data ced on k.id_co2__emission_data = ced.id WHERE " + " AND ".join(conditions)

    # 2. Execute the query with parameters to avoid SQL injection
    try:
        # Use pandas to read the SQL query directly, passing the connection and parameters
        filtered_df = pd.read_sql(query, db, params=params)
    except mysql.connector.Error as err:
        # Handle potential database errors gracefully
        raise HTTPException(status_code=500, detail=f"Database error: {err}")

    # 3. Clean the DataFrame for JSON serialization (replace NaNs with None)
    clean_df = filtered_df.replace({pd.NA: None})

    return {
        "keywords"  : keywords,
        "matches"   : len(clean_df),
        "results"   : clean_df.to_dict(orient="records")
    }

if __name__ == "__main__":
    # Provide sensible defaults for development if the env vars are not set
    HOST = os.getenv("HOST", "127.0.0.1")  # Default to localhost
    try:
        PORT = int(os.getenv("PORT", "9000"))  # Default to port 9000
    except ValueError:
        PORT = 9000  # If the value in PORT can't be converted to an int, default to 9000

    print(f"Starting server on {HOST}:{PORT}")
    uvicorn.run("main:app", host=HOST, port=PORT, reload=True)
