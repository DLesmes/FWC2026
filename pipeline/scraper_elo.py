import pandas as pd
import requests
import io
import os
import json

def load_team_mapping(map_path="data/team_mapping.json"):
    # Ensure this file exists in your data directory
    if os.path.exists(map_path):
        with open(map_path, 'r') as f:
            return json.load(f)
    return {}

def scrape_elo_ratings(output_path="data/elo_ratings.parquet"):
    url = "https://www.eloratings.net/World.tsv"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Read the file and let pandas infer columns without pre-defining names
        # This prevents the initial shift caused by hardcoded header lists
        df = pd.read_csv(io.StringIO(response.text), sep='\t', header=None)
        
        # Based on the eloratings structure, the Team name is usually the column
        # that contains string data. We can identify it and reorganize.
        # Let's drop columns that look like noise or index-shift artifacts:
        # After inspection, the team names are usually at index 1 or 2.
        
        # Manually cleaning: keep relevant columns by position if headers are unreliable
        # Column 1: Rank, Column 2: Team, Column 3: Elo rating
        relevant_cols = df.iloc[:, [1, 2, 3]]
        relevant_cols.columns = ["Rank", "Team_Code", "Elo Rating"]

        # Map the Team Name
        mapping = load_team_mapping()
        relevant_cols["Team_Name"] = relevant_cols["Team_Code"].map(mapping).fillna(relevant_cols["Team_Code"])

        # Ensure the directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Save to Parquet
        relevant_cols.to_parquet(output_path, index=False)
        print(f"Successfully cleaned and stored {len(df)} teams.")
        return relevant_cols

    except Exception as e:
        print(f"Error: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    scrape_elo_ratings()