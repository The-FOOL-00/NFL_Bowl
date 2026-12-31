import pandas as pd
import numpy as np

ct = pd.read_csv("data/combine_tracking.csv", low_memory=False)
hoop = ct[ct["drill_name"] == "RUN_THE_HOOP_DRILL"].copy()

print("Checking event_id vs attempt in RUN_THE_HOOP_DRILL:")
mult_attempts = []
for eid, g in hoop.groupby("event_id"):
    if g["attempt"].nunique() > 1:
        mult_attempts.append((eid, g["attempt"].unique().tolist()))
print(f"event_ids with multiple attempt values: {len(mult_attempts)}")

print("\nChecking players with multiple attempts (event_ids):")
for nid, g in hoop.groupby("nfl_id"):
    if g["event_id"].nunique() > 1:
        attempts_info = []
        for eid, eg in g.groupby("event_id"):
            attempts_info.append({
                "event_id": eid,
                "attempt_col": eg["attempt"].iloc[0],
                "frames": len(eg),
                "duration_s": (pd.to_datetime(eg["time"].iloc[-1]) - pd.to_datetime(eg["time"].iloc[0])).total_seconds()
            })
        print(f"nfl_id {nid}: {attempts_info}")
