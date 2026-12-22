# One-click 2026 Clinical and Physician file collector

## Run

Double-click `Run_2026_File_Pull.bat`. It finds folders named Clinical, CLFS, or Physician directly inside your Windows Downloads folder or this project folder. It copies files whose names or folder paths contain `2026` into `2026_pulled`, preserving the source folder and subfolder structure. ZIP files are extracted there, including ZIP files nested inside other ZIPs.

The collector uses Python's standard library. It needs no AI account, API key, package installation, or internet connection. No file contents are uploaded anywhere.

## Output and report

Collected files are under `2026_pulled/clinical` and `2026_pulled/physician`. `2026_pulled/pull_report.json` records the source folders, copied files, extracted entries, and any warnings. ZIP paths are checked before extraction to prevent files escaping the output folder.

If no source folders are found, create `Clinical` and/or `Physician` folders in Downloads, place the source files in them, and run the launcher again. Only 2026 matches are collected.
