import pandas as pd
import numpy as np

ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
hoop = ct[(ct["drill_name"] == "RUN_THE_HOOP_DRILL") & (ct["entity_type"] == "PLAYER")].copy()

print(f"Run the hoop rows: {len(hoop):,}")
print(f"Unique attempts: {hoop['event_id'].nunique()}")
print(f"Unique players: {hoop['nfl_id'].nunique()}")
print(hoop.groupby("draft_year")["nfl_id"].nunique())

# Check sample attempt
sample_event = hoop["event_id"].iloc[0]
sample = hoop[hoop["event_id"] == sample_event].sort_values("time")
print(f"\nSample attempt frames: {len(sample)}")
print(sample[["time", "x", "y", "s", "a", "dir"]].head(10))
