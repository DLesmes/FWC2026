import os
from pipeline.scraper_results import fetch_and_store_matches
from pipeline.scraper_elo import scrape_elo_ratings
from pipeline.scraper_tournament_xg import run_xg_pipeline
from pipeline.scraper_squad import scrape_squad_status

def run_full_pipeline():
    print("=" * 65)
    print("     RUNNING THE STREAMLINED FWC26 PREDICTOR DATA PIPELINE     ")
    print("=" * 65)
    
    # Ensure local data directory is created
    os.makedirs("data", exist_ok=True)
    
    # 1. Historical & Current Match Results (Over 4,000 matches!)
    fetch_and_store_matches()
    print("-" * 45)
    
    # 2. Live ELO Ratings
    scrape_elo_ratings()
    print("-" * 45)
    
    # 3. Live Tournament-Wide xG & xG Diff Stats (FotMob web page)
    run_xg_pipeline()
    print("-" * 45)
    
    # 4. Semifinal Squad Availability (Market Values, Injuries, Suspensions)
    scrape_squad_status()
    
    print("\n" + "=" * 65)
    print("     SUCCESS: REFACTORED DATA STORES GENERATED SUCCESSFULLY   ")
    print("=" * 65)

if __name__ == "__main__":
    run_full_pipeline()