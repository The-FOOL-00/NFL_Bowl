import json

with open("notebooks/final_submission_ready.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

global_scope = {}
for i, cell in enumerate(nb["cells"]):
    if cell["cell_type"] == "code":
        code = "".join(cell["source"])
        print(f"\n--- EXECUTING CELL {i} ---")
        exec(code, global_scope)

print("\n[ALL CELLS EXECUTED SUCCESSFULLY WITHOUT ERROR!]")
