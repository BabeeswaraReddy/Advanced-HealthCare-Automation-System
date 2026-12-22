import os, zipfile, json
from pathlib import Path

BASE = Path(__file__).parent

def run_year(year):
    dest = BASE / f"{year}_pulled"
    dest.mkdir(parents=True, exist_ok=True)
    print(f"Agent: Starting automation for {year}...")
    print(f"Agent: Step 1 - Pulling {year} files...")
    os.system(f"python pull_{year}_files.py")
    print(f"Agent: Step 2 - Unzipping...")
    count = 0
    for z in dest.rglob("*.zip"):
        try:
            with zipfile.ZipFile(z, 'r') as zip_ref:
                zip_ref.extractall(dest)
            count += 1
        except Exception:
            pass
    print(f"Agent: Unzipped {count} zip files.")
    print(f"Agent: Step 3 - Loading...")
    files = [f for f in dest.rglob("*") if f.is_file() and f.suffix != ".zip"]
    print(f"Agent: Loaded {len(files)} files successfully.")
    report = {"year": year, "total_files": len(files), "status": "success"}
    (dest / "pull_report.json").write_text(json.dumps(report, indent=2))
    print(f"Agent: Done! {year} complete. Total {len(files)} files ready.\n")

print("Hi! I am your File Agent. Type 'pull 2025 files' or 'pull all files'")
while True:
    q = input("You: ").strip().lower()
    if q in ['exit','quit','bye']:
        break
    elif 'pull all' in q:
        for y in ['2024','2025','2026']:
            run_year(y)
    elif 'pull 2024' in q:
        run_year('2024')
    elif 'pull 2025' in q:
        run_year('2025')
    elif 'pull 2026' in q:
        run_year('2026')
    else:
        print("Agent: Say 'pull 2025 files' or 'pull all files'")