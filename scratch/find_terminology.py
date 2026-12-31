import json

def inspect_nb(path):
    print(f"=== {path} ===")
    with open(path, "r", encoding="utf-8") as f:
        nb = json.load(f)
    for idx, cell in enumerate(nb["cells"]):
        src = "".join(cell.get("source", []))
        for line in src.splitlines():
            if any(term in line.lower() for term in ["standardized", "beta", "β"]):
                print(f"  Cell {idx} ({cell.get('cell_type')}): {line}")
        for out in cell.get("outputs", []):
            if "text" in out:
                for line in "".join(out["text"]).splitlines():
                    if any(term in line.lower() for term in ["standardized", "beta", "β"]):
                        print(f"    [Output Cell {idx}]: {line}")

inspect_nb("notebooks/final_submission_ready.ipynb")

print("\n=== writeup/submission_writeup.md ===")
with open("writeup/submission_writeup.md", "r", encoding="utf-8") as f:
    for i, line in enumerate(f, 1):
        if any(term in line.lower() for term in ["standardized", "beta", "β"]):
            print(f"  Line {i}: {line.strip()}")
