import json

with open("kaggle_notebook/notebook33eb635f7a.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

print(f"Total cells: {len(nb.get('cells', []))}")
for i, cell in enumerate(nb.get("cells", [])):
    source = "".join(cell.get("source", []))
    print(f"\n--- CELL {i} ({cell.get('cell_type')}) ---")
    print(source[:500])
    if len(source) > 500:
        print("... [truncated]")
