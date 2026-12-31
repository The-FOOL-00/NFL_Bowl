import json
import io
import contextlib
import base64
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def run_and_save_notebook(nb_path):
    with open(nb_path, "r", encoding="utf-8") as f:
        nb = json.load(f)
        
    global_scope = {}
    exec_idx = 1
    for cell in nb["cells"]:
        if cell["cell_type"] == "code":
            code = "".join(cell["source"])
            f_out = io.StringIO()
            with contextlib.redirect_stdout(f_out):
                exec(code, global_scope)
            out_str = f_out.getvalue()
            cell["execution_count"] = exec_idx
            exec_idx += 1
            cell["outputs"] = []
            if out_str:
                cell["outputs"].append({
                    "name": "stdout",
                    "output_type": "stream",
                    "text": out_str.splitlines(keepends=True)
                })
            if plt.get_fignums():
                buf = io.BytesIO()
                plt.savefig(buf, format="png", bbox_inches="tight", dpi=150)
                buf.seek(0)
                img_b64 = base64.b64encode(buf.read()).decode("ascii")
                plt.close("all")
                cell["outputs"].append({
                    "data": {
                        "image/png": img_b64,
                        "text/plain": ["<Figure size 1400x550 with 2 Axes>"]
                    },
                    "metadata": {},
                    "output_type": "display_data"
                })
                
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)
    print(f"Pre-executed and saved outputs to {nb_path}")

run_and_save_notebook("notebooks/quantifying_the_arc_combine_to_nfl.ipynb")
run_and_save_notebook("notebooks/final_submission_ready.ipynb")

