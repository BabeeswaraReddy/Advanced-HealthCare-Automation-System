# CMS CLFS MySQL preprocessing project

This project preprocesses the CMS Clinical Laboratory Fee Schedule (CLFS) public-use file and loads it into MySQL. It retains all nine CMS fields available in the expanded CSV: year, HCPCS, modifier, effective date, indicator, rate, short description, long description, and extended long description.

The table also includes the carrier, fee-schedule ID, and type-code columns from the sample fee-schedule layout.

## Files

- `create_clfs_mysql_table.sql` creates the `cms_data` schema and full table for a new database.
- `upgrade_clfs_mysql_table.sql` adds the preprocessing columns to the earlier eight-column table without deleting its rows.
- `load_clfs_to_mysql.py` validates, normalizes, and upserts CMS rows.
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
```

## GitHub notes

Commit the SQL scripts, Python loader, README, and `.gitignore`. Do not commit passwords, MySQL connection settings, or local database files. Review CMS and AMA licensing before publishing source data or description fields to a public repository.
