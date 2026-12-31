import json

nb = json.load(open("notebooks/final_submission_ready.ipynb", encoding="utf-8"))
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] == "code":
        print(f"=== Cell {i} (Execution Count: {c.get('execution_count')}) ===")
        for out in c.get("outputs", []):
            if out.get("output_type") == "stream":
                print("".join(out.get("text", [])))
            elif out.get("output_type") == "display_data":
                img_len = len(out.get("data", {}).get("image/png", ""))
                print(f"[Display Data: Image embedded, length = {img_len} chars]")
