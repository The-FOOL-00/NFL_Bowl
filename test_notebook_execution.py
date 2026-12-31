import json
import time
import matplotlib
matplotlib.use("Agg")

with open("notebooks/quantifying_the_arc_combine_to_nfl.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

print(f"Notebook has {len(nb['cells'])} cells.")
global_scope = {}
start = time.time()
for i, cell in enumerate(nb["cells"]):
    if cell["cell_type"] == "code":
        code = "".join(cell["source"])
        print(f"--- Executing Cell {i} ---")
        t0 = time.time()
        exec(code, global_scope)
        print(f"Cell {i} completed in {time.time() - t0:.2f}s")

elapsed = time.time() - start
print(f"\n==================================================================")
print(f"SUCCESS: All notebook cells executed cleanly in {elapsed:.2f} seconds!")
print(f"==================================================================")
