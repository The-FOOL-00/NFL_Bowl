import subprocess
import sys
from pathlib import Path

files = [
    "game_tracking_2023.csv",
    "game_tracking_2024.csv",
    "game_tracking_2025.csv"
]

data_dir = Path("./data")
data_dir.mkdir(exist_ok=True)

for f in files:
    target = data_dir / f
    if target.exists() and target.stat().st_size > 10000000:
        print(f"{f} already exists ({target.stat().st_size / (1024*1024):.1f} MB), skipping.")
        continue
        
    print(f"\n==========================================")
    print(f"Downloading {f} via Kaggle CLI...")
    print(f"==========================================")
    cmd = [
        "kaggle", "competitions", "download",
        "-c", "nfl-big-data-bowl-2027",
        "-f", f"nfl-big-data-bowl-2027/{f}",
        "-p", str(data_dir)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Error downloading {f}:\n{res.stderr}")
    else:
        print(f"Downloaded output: {res.stdout.strip()}")
        zip_file = data_dir / f"{f}.zip"
        if zip_file.exists():
            import zipfile
            print(f"Unzipping {zip_file}...")
            with zipfile.ZipFile(zip_file, 'r') as z:
                z.extractall(data_dir)
            zip_file.unlink()
            print(f"Extracted {f} successfully.")

print("\nAll game tracking downloads complete!")
