"""Load the CMS CLFS PUF file into the MySQL fee-schedule table.

Install once:
    python -m pip install mysql-connector-python

Example:
    set MYSQL_HOST=localhost
    set MYSQL_PORT=3306
    set MYSQL_DATABASE=your_database_name
    set MYSQL_USER=your_user
    set MYSQL_PASSWORD=your_password
    python load_clfs_to_mysql.py --source PUF_CLFS_CY2026_Q4V1.txt --carrier-id 01112 --fee-schedule-id 05
"""

from __future__ import annotations

import argparse
import csv
import os
from datetime import datetime
from decimal import Decimal
from pathlib import Path

REQUIRED_COLUMNS = {"YEAR", "HCPCS", "MOD", "EFF_DATE", "INDICATOR", "RATE", "SHORTDESC"}


def find_data_start(lines: list[str]) -> tuple[int, str]:
    for index, line in enumerate(lines):
        header = line.strip().lstrip("\ufeff")
        if header.startswith("YEAR~HCPCS~"):
            return index, "~"
        if header.startswith('"YEAR","HCPCS"') or header.startswith("YEAR,HCPCS"):
            return index, ","
    raise ValueError("The CMS CLFS header (YEAR~HCPCS~...) was not found.")


def read_clfs_rows(source: Path, carrier_id: str, schedule_id: str, type_code: str):
    lines = source.read_text(encoding="utf-8-sig").splitlines()
    header_index, delimiter = find_data_start(lines)
    reader = csv.DictReader(lines[header_index:], delimiter=delimiter)
    columns = {field.strip() for field in reader.fieldnames or []}
    missing = REQUIRED_COLUMNS - columns
    if missing:
        raise ValueError(f"Required columns missing: {sorted(missing)}")

    for line_number, row in enumerate(reader, start=header_index + 2):
        if not row or not row.get("HCPCS"):
            continue
        try:
            # The CLFS PUF has one rate; use it for both sample-table price columns.
            rate = Decimal(row["RATE"].strip())
            effective_date = datetime.strptime(row["EFF_DATE"].strip(), "%Y%m%d").date()
            indicator = row["INDICATOR"].strip().upper()
            if indicator not in {"N", "L"}:
                raise ValueError(f"unexpected INDICATOR {indicator!r}")
            yield (
                row["HCPCS"].strip().upper(),       # procedure_code
                carrier_id,                           # mdcr_carrier_id
                schedule_id,                          # mdcr_fee_schd_id
                row["MOD"].strip().upper(),          # pcd_modifier
                int(row["YEAR"].strip()),            # procedure_fee_year
                effective_date,                        # effective_date
                indicator,                             # pricing_indicator
                rate,                                 # fee_schd_price
                rate,                                 # pos_fee_schd_price
                type_code,                            # fee_schd_type_code
                row["SHORTDESC"].strip(),            # short_description
                (row.get("LONGDESC") or "").strip() or None,
                (row.get("EXTENDEDLONGDESC") or "").strip() or None,
                source.name,                          # source_file
            )
        except (KeyError, ValueError, ArithmeticError) as exc:
            raise ValueError(f"Invalid record on source line {line_number}: {exc}") from exc


UPSERT_SQL = """
INSERT INTO cms_clfs_fee_schedule (
    procedure_code, mdcr_carrier_id, mdcr_fee_schd_id, pcd_modifier,
    procedure_fee_year, effective_date, pricing_indicator, fee_schd_price,
    pos_fee_schd_price, fee_schd_type_code, short_description,
    long_description, extended_long_description, source_file
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON DUPLICATE KEY UPDATE
    pricing_indicator = VALUES(pricing_indicator),
    fee_schd_price = VALUES(fee_schd_price),
    pos_fee_schd_price = VALUES(pos_fee_schd_price),
    fee_schd_type_code = VALUES(fee_schd_type_code),
    short_description = VALUES(short_description),
    long_description = VALUES(long_description),
    extended_long_description = VALUES(extended_long_description),
    source_file = VALUES(source_file),
    loaded_at = CURRENT_TIMESTAMP
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Load CMS CLFS PUF data into MySQL.")
    parser.add_argument("--source", default="PUF_CLFS_CY2026_Q4V1.txt")
    parser.add_argument("--carrier-id", required=True, help="Example: 01112")
    parser.add_argument("--fee-schedule-id", required=True, help="Example: 05")
    parser.add_argument("--type-code", default="R", help="Default: R")
    parser.add_argument("--host", default=os.getenv("MYSQL_HOST", "localhost"))
    parser.add_argument("--port", type=int, default=int(os.getenv("MYSQL_PORT", "3306")))
    parser.add_argument("--database", default=os.getenv("MYSQL_DATABASE"))
    parser.add_argument("--user", default=os.getenv("MYSQL_USER"))
    parser.add_argument("--password", default=os.getenv("MYSQL_PASSWORD"))
    args = parser.parse_args()

    if not all((args.database, args.user, args.password)):
        parser.error("Provide --database, --user, and --password, or set MYSQL_DATABASE, MYSQL_USER, MYSQL_PASSWORD.")
    if len(args.carrier_id) > 5 or len(args.fee_schedule_id) > 2 or len(args.type_code) != 1:
        parser.error("carrier-id must be at most 5 characters; fee-schedule-id at most 2; type-code exactly 1.")

    try:
        import mysql.connector
    except ImportError as exc:
        raise SystemExit("Install the MySQL driver first: python -m pip install mysql-connector-python") from exc

    records = list(read_clfs_rows(Path(args.source), args.carrier_id, args.fee_schedule_id, args.type_code))
    connection = mysql.connector.connect(
        host=args.host, port=args.port, database=args.database,
        user=args.user, password=args.password,
    )
    try:
        with connection.cursor() as cursor:
            cursor.executemany(UPSERT_SQL, records)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

    print(f"Loaded or updated {len(records):,} rows in cms_clfs_fee_schedule.")


if __name__ == "__main__":
    main()
