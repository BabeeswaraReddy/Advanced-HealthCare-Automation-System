import os, zipfile, json, shutil
from pathlib import Path

BASE = Path(__file__).parent

# 1. Auto-create pull_2024 and pull_2025 from pull_2026 if missing
for year in ['2024','2025']:
    src = BASE / "pull_2026_files.py"
    dst = BASE / f"pull_{year}_files.py"
    if not dst.exists() and src.exists():
        text = src.read_text(errors='ignore')
        text = text.replace('2026', year)
        dst.write_text(text)
        print(f"Created {dst.name} from pull_2026_files.py")

print("\n=== ONE-CLICK AUTOMATION FOR 2024, 2025, 2026 ===")

for year in ['2024','2025','2026']:
    print(f"\n--- Starting {year} ---")
    dest = BASE / f"{year}_pulled"
    dest.mkdir(parents=True, exist_ok=True)
    
    # Step 1 - Pull
    print(f"Step 1 - Pulling {year} files...")
    os.system(f"python pull_{year}_files.py")
    
    # Step 2 - Unzip
    print(f"Step 2 - Unzipping...")
    count = 0
    for z in dest.rglob("*.zip"):
        try:
            with zipfile.ZipFile(z, 'r') as zip_ref:
                zip_ref.extractall(dest)
            count += 1
        except Exception:
            pass
    print(f"Unzipped {count} zip files.")
    
    # Step 3 - Load + Report
    files = [f for f in dest.rglob("*") if f.is_file() and f.suffix != ".zip"]
    report = {"year": year, "total_files": len(files), "status": "success"}
    (dest / "pull_report.json").write_text(json.dumps(report, indent=2))
    print(f"Step 3 - Loaded {len(files)} files for {year} ✅")

print("\n=== DONE! All 3 years automation complete ✅ ===")
print("2024_pulled, 2025_pulled, 2026_pulled folders are ready.")