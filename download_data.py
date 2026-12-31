import subprocess
import sys
from pathlib import Path

files = [
    "combine_results.csv",
    "games.csv",
    "player_career_successes.csv",
    "combine_tracking.csv",
    "player_play.csv"
]

data_dir = Path("./data")
data_dir.mkdir(exist_ok=True)

for f in files:
    target = data_dir / f
    if target.exists():
        print(f"{f} already exists, skipping.")
        continue
    print(f"Downloading {f}...")
    cmd = [
        "kaggle", "competitions", "download",
        "-c", "nfl-big-data-bowl-2027",
        "-f", f"nfl-big-data-bowl-2027/{f}",
        "-p", str(data_dir)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Error downloading {f}: {res.stderr}")
    else:
        print(f"Downloaded {f}: {res.stdout.strip()}")
        # Check if downloaded as zip
        zip_file = data_dir / f"{f}.zip"
        if zip_file.exists():
            import zipfile
            print(f"Unzipping {zip_file}...")
            with zipfile.ZipFile(zip_file, 'r') as z:
                z.extractall(data_dir)
            zip_file.unlink()

print("All downloads finished.")
