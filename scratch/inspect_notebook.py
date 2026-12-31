import json

with open("notebooks/final_submission_ready.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

for i, cell in enumerate(nb["cells"]):
    print(f"\n==================== CELL {i} ({cell['cell_type']}) ====================")
    print("".join(cell["source"]))
