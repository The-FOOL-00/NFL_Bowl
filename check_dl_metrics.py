import pandas as pd

pp = pd.read_csv("data/player_play.csv", low_memory=False)
dl_edge = pp[pp["lined_up_position"].isin(["EDGE", "INTERIOR_LINE", "DE", "DT", "NT", "OLB"])].copy()
print(f"Total DL/EDGE plays: {len(dl_edge):,}")
print("Non-null counts in DL/EDGE plays:")
for col in ["player_get_off", "time_to_pressure", "time_to_qb_hurry", "sack", "quick_pressure", "unblocked_pressure", "blitzing"]:
    val = dl_edge[col].notna().sum()
    print(f"  {col}: {val:,} ({val/len(dl_edge)*100:.2f}%)")
