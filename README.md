# CMS CLFS data loader

This project loads the CMS Clinical Laboratory Fee Schedule (CLFS) public-use
file into a local SQLite database and produces portable output files.

## Requirements

- Python 3.10 or later
- No third-party packages

## Run

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" .\cms_clfs_loader.py
```

The command creates these local files:

- `cms_clfs.db` — SQLite database with the `cms_clfs_rate` table and
  `vw_cms_clfs_rate` view.
- `output/cms_clfs_rates.csv` — clean, query-ready rate table.
- `output/cms_clfs_summary.json` — record counts and output schema.

Generated files are excluded by `.gitignore`, so source code can be committed
without committing derived database/output artifacts.

## Custom paths

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" .\cms_clfs_loader.py `
  --source .\PUF_CLFS_CY2026_Q4V1.txt `
  --database .\cms_clfs.db `
  --output-dir .\output
```
