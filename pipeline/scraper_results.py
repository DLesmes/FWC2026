import pandas as pd
import os

def fetch_and_store_matches(output_path="data/matches.parquet"):
    url = "https://raw.githubusercontent.com/martj42/international_results/master/results.csv"
    print("Fetching historical matches from open source repository...")
    
    df = pd.read_csv(url)
    df['date'] = pd.to_datetime(df['date'])
    
    # Apply our Legacy + Golden Window filter (2020 to 2026)
    df_filtered = df[df['date'] >= '2020-01-01'].copy()
    
    # Feature engineering checkpoint: Generate unique match IDs
    df_filtered['match_id'] = (
        df_filtered['date'].dt.strftime('%Y%m%d') + "_" + 
        df_filtered['home_team'].str.replace(" ", "") + "_" + 
        df_filtered['away_team'].str.replace(" ", "")
    )
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df_filtered.to_parquet(output_path, index=False)
    print(f"Successfully saved {len(df_filtered)} historical matches to Parquet.")

if __name__ == "__main__":
    fetch_and_store_matches()