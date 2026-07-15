#%%
import pandas as pd

#%%
path = "../data/tournament_xg_stats.parquet"
df = pd.read_parquet(path)
df
# %%
path = "../data/elo_ratings.parquet"
df = pd.read_parquet(path)
df

# %%
path = "../data/squad_status.parquet"
df = pd.read_parquet(path)
df
# %%
path = "../data/matches.parquet"
df = pd.read_parquet(path)
df
# %%
