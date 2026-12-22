# CMS CLFS MySQL preprocessing project

This project preprocesses the CMS Clinical Laboratory Fee Schedule (CLFS) public-use file and loads it into MySQL. It retains all nine CMS fields available in the expanded CSV: year, HCPCS, modifier, effective date, indicator, rate, short description, long description, and extended long description.

The table also includes the carrier, fee-schedule ID, and type-code columns from the sample fee-schedule layout.

## One-click 2026 CMS retrieval agent

Double-click `run_cms_2026_agent.bat` to discover every current 2026 CMS file
in the Clinical Laboratory and Physician carrier pages, download it, and unzip
all ZIP archives. It writes original downloads and extracted contents under
`cms_2026_files/` and records a complete audit manifest. See `CHATGPT_AGENT.md`
for the operating details and a ready-to-use ChatGPT review prompt.

## OpenAI-powered retrieval review

Install the OpenAI client once:

```powershell
py -3 -m pip install -r requirements.txt
```

Set `OPENAI_API_KEY` as a Windows user environment variable, then double-click
`run_cms_2026_ai_agent.bat`. It downloads and extracts the CMS files, then asks
the configured OpenAI model to summarize the manifest in
`cms_2026_files/ai_review.md`. Only CMS source URLs and file metadata are sent
to OpenAI; file contents, local paths, and raw error messages are not sent.
The API request may incur OpenAI usage charges.

For a preview without downloading, run:

```powershell
py -3 cms_2026_ai_agent.py --dry-run
```

Set `OPENAI_MODEL` to change the default `gpt-4o-mini` model.

## Files

- `create_clfs_mysql_table.sql` creates the `cms_data` schema and full table for a new database.
- `upgrade_clfs_mysql_table.sql` adds the preprocessing columns to the earlier eight-column table without deleting its rows.
- `load_clfs_to_mysql.py` validates, normalizes, and upserts CMS rows.
- The 2024 CLFS CSV can be loaded into the same CLFS table.
- `PUF_CLFS_CY2026_Q4V1.csv` is the preferred source because it includes the long descriptions.
- `extend_cms_table_for_pfs.sql` extends the existing table for PFALL27A; it does not create a second table.
- `load_pfs_to_existing_mysql_table.py` streams and loads physician-fee data in 5,000-row batches.

## Create or upgrade the table

In MySQL Workbench, connect to `Bunny@localhost:3306` and execute one script:

- New database/table: `create_clfs_mysql_table.sql`
- Existing eight-column table: `upgrade_clfs_mysql_table.sql`

## Install and load

```powershell
python -m pip install mysql-connector-python
python load_clfs_to_mysql.py --host localhost --port 3306 --source PUF_CLFS_CY2026_Q4V1.csv --carrier-id 01112 --fee-schedule-id 05 --database cms_data --user Bunny --password "YOUR_PASSWORD"
```

The load is repeatable: matching records are updated instead of duplicated.

To load the 2024 CLFS CSV into the existing `cms_data.cms_clfs_fee_schedule` table,
run this from the project folder in PowerShell. The loader prompts for the MySQL
password; it does not create a table.

```powershell
python load_clfs_to_mysql.py --host localhost --port 3306 --source "C:\Users\irala\Downloads\24clabq4\CLFS 2024 Q4V1.csv" --carrier-id 01112 --fee-schedule-id 05 --type-code R --expected-year 2024 --database cms_data --user Bunny
```

## Load the physician fee schedule into the same table

Run `extend_cms_table_for_pfs.sql` once in MySQL Workbench, then run:

```powershell
python load_pfs_to_existing_mysql_table.py --source "C:\Users\irala\Downloads\pfrev27a\PFALL27A.txt" --host localhost --port 3306 --database cms_data --user Bunny --password "YOUR_PASSWORD"
```

The 2027 physician file has 17 fields per record. Its shared pricing fields are loaded into the existing columns; all 17 original fields are preserved in `pfs_source_fields` JSON. No new table is created.

## Verify

```sql
SELECT COUNT(*) AS total_rows
FROM cms_data.cms_clfs_fee_schedule;

SELECT procedure_code, pcd_modifier, effective_date, fee_schd_price,
       pricing_indicator, short_description, long_description
FROM cms_data.cms_clfs_fee_schedule
ORDER BY procedure_code
LIMIT 20;

SELECT procedure_fee_year, COUNT(*) AS row_count
FROM cms_data.cms_clfs_fee_schedule
WHERE fee_schedule_program = 'CLFS'
  AND procedure_fee_year IN (2024, 2025, 2026)
GROUP BY procedure_fee_year
ORDER BY procedure_fee_year;
```

## GitHub notes

Commit the SQL scripts, Python loader, README, and `.gitignore`. Do not commit passwords, MySQL connection settings, or local database files. Review CMS and AMA licensing before publishing source data or description fields to a public repository.
