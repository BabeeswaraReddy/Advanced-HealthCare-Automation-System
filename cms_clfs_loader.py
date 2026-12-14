# cms_clfs_loader.py
"""Load CMS CLFS data and create portable output files.

Example:
    python cms_clfs_loader.py --source PUF_CLFS_CY2026_Q4V1.txt
"""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

REQUIRED_COLUMNS = {
    "YEAR", "HCPCS", "MOD", "EFF_DATE", "INDICATOR", "RATE", "SHORTDESC"
}


def locate_header(lines: list[str]) -> tuple[int, str]:
    """Locate the CMS data header and determine its delimiter."""
    for index, line in enumerate(lines):
        normalized = line.strip().lstrip("\ufeff")
        if normalized.startswith("YEAR~HCPCS~"):
            return index, "~"
        if normalized.startswith('"YEAR","HCPCS"') or normalized.startswith("YEAR,HCPCS"):
            return index, ","
    raise ValueError("Could not find a CLFS header row.")


def parse_rate_to_cents(value: str) -> int:
    """Use integer cents to avoid floating-point currency errors."""
    try:
        amount = Decimal(value.strip())
    except InvalidOperation as exc:
        raise ValueError(f"Invalid RATE value: {value!r}") from exc

    if amount < 0:
        raise ValueError(f"RATE cannot be negative: {value!r}")

    return int((amount * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def normalize_row(row: dict[str, str]) -> tuple:
    year = int(row["YEAR"].strip())
    hcpcs = row["HCPCS"].strip().upper()
    modifier = row["MOD"].strip().upper()
    effective_date = row["EFF_DATE"].strip()
    indicator = row["INDICATOR"].strip().upper()
    short_description = row["SHORTDESC"].strip()
    rate_cents = parse_rate_to_cents(row["RATE"])

    if len(hcpcs) != 5 or not hcpcs.isalnum():
        raise ValueError(f"Invalid HCPCS code: {hcpcs!r}")

    if indicator not in {"N", "L"}:
        raise ValueError(f"Unexpected INDICATOR for {hcpcs}: {indicator!r}")

    parsed_date = datetime.strptime(effective_date, "%Y%m%d").date()
    if parsed_date.year != year:
        raise ValueError(
            f"YEAR/EFF_DATE mismatch for {hcpcs}: {year} vs {effective_date}"
        )

    return (
        year,
        hcpcs,
        modifier,
        effective_date,
        indicator,
        rate_cents,
        short_description,
    )


def create_schema(connection: sqlite3.Connection) -> None:
    connection.executescript("""
        PRAGMA foreign_keys = ON;

        CREATE TABLE IF NOT EXISTS cms_clfs_rate (
            year              INTEGER NOT NULL,
            hcpcs             TEXT    NOT NULL,
            modifier          TEXT    NOT NULL DEFAULT '',
            effective_date    TEXT    NOT NULL, -- YYYYMMDD
            indicator         TEXT    NOT NULL CHECK (indicator IN ('N', 'L')),
            rate_cents        INTEGER NOT NULL CHECK (rate_cents >= 0),
            short_description TEXT    NOT NULL,

            PRIMARY KEY (year, hcpcs, modifier, effective_date)
        );

        CREATE INDEX IF NOT EXISTS ix_clfs_hcpcs_date
            ON cms_clfs_rate (hcpcs, effective_date);

        CREATE INDEX IF NOT EXISTS ix_clfs_indicator
            ON cms_clfs_rate (indicator);

        CREATE VIEW IF NOT EXISTS vw_cms_clfs_rate AS
        SELECT
            year,
            hcpcs,
            NULLIF(modifier, '') AS modifier,
            effective_date,
            indicator,
            rate_cents / 100.0 AS rate,
            short_description,
            CASE indicator
                WHEN 'N' THEN 'National payment amount'
                WHEN 'L' THEN 'Local contractor pricing / no national rate'
            END AS pricing_type
        FROM cms_clfs_rate;
    """)


def load_clfs_file(source_file: str | Path, database_file: str | Path) -> int:
    source_file = Path(source_file)
    database_file = Path(database_file)

    lines = source_file.read_text(encoding="utf-8-sig").splitlines()
    header_index, delimiter = locate_header(lines)

    reader = csv.DictReader(lines[header_index:], delimiter=delimiter)
    if not reader.fieldnames:
        raise ValueError("The source file has no header.")

    columns = {column.strip() for column in reader.fieldnames}
    missing = REQUIRED_COLUMNS - columns
    if missing:
        raise ValueError(f"Required columns missing: {sorted(missing)}")

    records = []
    for line_number, row in enumerate(reader, start=header_index + 2):
        if not row or not any(row.values()):
            continue
        try:
            records.append(normalize_row(row))
        except Exception as exc:
            raise ValueError(f"Invalid record at source line {line_number}: {exc}") from exc

    with sqlite3.connect(database_file) as connection:
        create_schema(connection)

        connection.executemany("""
            INSERT INTO cms_clfs_rate (
                year, hcpcs, modifier, effective_date,
                indicator, rate_cents, short_description
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(year, hcpcs, modifier, effective_date) DO UPDATE SET
                indicator = excluded.indicator,
                rate_cents = excluded.rate_cents,
                short_description = excluded.short_description;
        """, records)

    return len(records)


def write_outputs(database_file: str | Path, output_directory: str | Path) -> tuple[Path, Path]:
    """Export a clean table CSV and a small summary suitable for sharing."""
    database_file = Path(database_file)
    output_directory = Path(output_directory)
    output_directory.mkdir(parents=True, exist_ok=True)

    table_file = output_directory / "cms_clfs_rates.csv"
    summary_file = output_directory / "cms_clfs_summary.json"

    with sqlite3.connect(database_file) as connection:
        rows = connection.execute("""
            SELECT
                year,
                hcpcs,
                COALESCE(modifier, '') AS modifier,
                effective_date,
                indicator,
                printf('%.2f', rate) AS rate,
                short_description,
                pricing_type
            FROM vw_cms_clfs_rate
            ORDER BY year, hcpcs, modifier, effective_date
        """)

        with table_file.open("w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow([
                "year", "hcpcs", "modifier", "effective_date", "indicator",
                "rate", "short_description", "pricing_type",
            ])
            writer.writerows(rows)

        total_records = connection.execute(
            "SELECT COUNT(*) FROM cms_clfs_rate"
        ).fetchone()[0]
        indicator_counts = dict(connection.execute("""
            SELECT indicator, COUNT(*)
            FROM cms_clfs_rate
            GROUP BY indicator
            ORDER BY indicator
        """))

    summary = {
        "database": database_file.name,
        "total_records": total_records,
        "records_by_indicator": indicator_counts,
        "output_columns": [
            "year", "hcpcs", "modifier", "effective_date", "indicator",
            "rate", "short_description", "pricing_type",
        ],
    }
    summary_file.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return table_file, summary_file


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Load CMS CLFS data into SQLite and export clean output files."
    )
    parser.add_argument(
        "--source",
        default="PUF_CLFS_CY2026_Q4V1.txt",
        help="CMS source .txt or .csv file (default: PUF_CLFS_CY2026_Q4V1.txt)",
    )
    parser.add_argument(
        "--database",
        default="cms_clfs.db",
        help="SQLite database path (default: cms_clfs.db)",
    )
    parser.add_argument(
        "--output-dir",
        default="output",
        help="Directory for generated CSV and JSON files (default: output)",
    )
    args = parser.parse_args()

    row_count = load_clfs_file(args.source, args.database)
    table_file, summary_file = write_outputs(args.database, args.output_dir)

    print(f"Loaded {row_count:,} CMS CLFS records.")
    print(f"Table output:   {table_file}")
    print(f"Summary output: {summary_file}")


if __name__ == "__main__":
    main()
