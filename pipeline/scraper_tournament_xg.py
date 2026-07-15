import json
import os
import requests
import pandas as pd
from bs4 import BeautifulSoup

def fetch_fotmob_stats(url):
    """
    Fetches a FotMob stats page, extracts the Next.js __NEXT_DATA__ state,
    and safely retrieves the statistical payload with strict type casting.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Referer": "https://www.google.com/"
    }
    
    print(f"Fetching URL: {url}")
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return []
        
    soup = BeautifulSoup(response.text, "html.parser")
    next_data_script = soup.find("script", attrs={"id": "__NEXT_DATA__"})
    
    if not next_data_script:
        print("Error: Could not find __NEXT_DATA__ script tag on page.")
        return []
        
    try:
        data = json.loads(next_data_script.string)
    except Exception as e:
        print(f"Error parsing JSON state: {e}")
        return []
        
    # Recursive search to perfectly locate the array of team statistics
    def find_stats_list(obj):
        if isinstance(obj, list) and len(obj) > 0 and isinstance(obj[0], dict):
            if "statValue" in obj[0] and ("teamId" in obj[0] or "nameAndSubstatValue" in obj[0]):
                return obj
        if isinstance(obj, dict):
            for k, v in obj.items():
                res = find_stats_list(v)
                if res is not None:
                    return res
        elif isinstance(obj, list):
            for item in obj:
                res = find_stats_list(item)
                if res is not None:
                    return res
        return None

    stats_data = find_stats_list(data)
    
    if not stats_data:
        print("Error: Could not locate the stats array in the JSON payload.")
        return []
        
    # Structure data into clean records and explicitly cast to Float
    parsed_items = []
    for item in stats_data:
        if not isinstance(item, dict):
            continue
            
        # 1. Safely extract team name
        team_name = "Unknown"
        if "name" in item:
            team_name = item["name"]
        elif "nameAndSubstatValue" in item and isinstance(item["nameAndSubstatValue"], dict):
            team_name = item["nameAndSubstatValue"].get("name", "Unknown")
            
        # 2. Safely extract the primary stat (e.g., xG or xG_Diff)
        stat_val_raw = item.get("statValue", 0)
        if isinstance(stat_val_raw, dict):
            stat_val_raw = stat_val_raw.get("value", 0)
            
        # 3. Strict Type Casting to float
        try:
            stat_val = float(stat_val_raw)
        except (ValueError, TypeError):
            stat_val = 0.0
            
        parsed_items.append({
            "team_id": item.get("teamId") or item.get("id"),
            "team_name": team_name,
            "stat_value": stat_val
        })
        
    return parsed_items

def run_xg_pipeline(output_path="data/tournament_xg_stats.parquet"):
    # League 77 is the FIFA World Cup; Season 24254 corresponds to World Cup 2026.
    league_id = 77
    season_id = 24254
    
    xg_url = f"https://www.fotmob.com/leagues/{league_id}/stats/season/{season_id}/teams/expected_goals_team"
    xg_diff_url = f"https://www.fotmob.com/leagues/{league_id}/stats/season/{season_id}/teams/_xg_diff_team"
    
    print("--- Scraping Expected Goals (xG) ---")
    xg_data = fetch_fotmob_stats(xg_url)
    
    print("\n--- Scraping xG Difference (xG Diff) ---")
    xg_diff_data = fetch_fotmob_stats(xg_diff_url)
    
    if not xg_data:
        print("Error: No xG data retrieved. Exiting.")
        return
        
    # Parse into DataFrames and rename only the core statistic
    df_xg = pd.DataFrame(xg_data).rename(columns={"stat_value": "xG"})
    
    if xg_diff_data:
        df_xg_diff = pd.DataFrame(xg_diff_data).rename(columns={"stat_value": "xG_Diff"})
        
        # Merge datasets securely on team_id
        df_merged = pd.merge(
            df_xg[["team_id", "team_name", "xG"]],
            df_xg_diff[["team_id", "xG_Diff"]],
            on="team_id",
            how="outer"
        )
    else:
        print("Warning: xG difference data was unavailable. Proceeding with raw xG only.")
        df_merged = df_xg
        
    # Sort as floats
    df_merged = df_merged.sort_values(by="xG", ascending=False).reset_index(drop=True)
    
    # Save results to a Parquet file 
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df_merged.to_parquet(output_path, index=False)
    
    print(f"\nSuccess! Exported cleanly merged team stats to: {output_path}")
    print("\nTop 10 Teams preview:")
    print(df_merged.head(10).to_string())

if __name__ == "__main__":
    run_xg_pipeline()