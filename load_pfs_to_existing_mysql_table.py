"""Preprocess PFALL27A.txt and load it into the existing CMS MySQL table.

The script creates no database objects. Run extend_cms_table_for_pfs.sql in
MySQL Workbench before running this loader.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

TABLE_NAME = "cms_clfs_fee_schedule"
EXPECTED_FIELDS = 17
BATCH_SIZE = 5_000

UPSERT_SQL = """
INSERT INTO cms_clfs_fee_schedule (
    procedure_code, mdcr_carrier_id, mdcr_fee_schd_id, pcd_modifier,
    procedure_fee_year, effective_date, pricing_indicator, fee_schd_price,
    pos_fee_schd_price, fee_schd_type_code, short_description,
    long_description, extended_long_description, source_file,
    fee_schedule_program, pfs_qpp_indicator, pfs_source_fields
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON DUPLICATE KEY UPDATE
    fee_schd_price = VALUES(fee_schd_price),
    pos_fee_schd_price = VALUES(pos_fee_schd_price),
    fee_schd_type_code = VALUES(fee_schd_type_code),
    source_file = VALUES(source_file),
    pfs_source_fields = VALUES(pfs_source_fields),
    loaded_at = CURRENT_TIMESTAMP
"""


def decimal_value(value: str, field_number: int, line_number: int) -> Decimal:
    try:
        return Decimal(value.strip())
    except InvalidOperation as exc:
        raise ValueError(
            f"Invalid price in field {field_number} at source line {line_number}: {value!r}"
        ) from exc


def pfs_records(source: Path, skip_records: int = 0):
    data_records_seen = 0
    with source.open("r", encoding="utf-8-sig", newline="") as handle:
        for line_number, fields in enumerate(csv.reader(handle), start=1):
            if not fields:
                continue
            # CMS places copyright notices after the last quoted data record.
            if len(fields) == 1 and fields[0].startswith("TRL-"):
                continue
            if len(fields) != EXPECTED_FIELDS:
                raise ValueError(
                    f"Expected {EXPECTED_FIELDS} fields at source line {line_number}; found {len(fields)}."
                )

            data_records_seen += 1
            if data_records_seen <= skip_records:
                continue

            values = [field.strip() for field in fields]
            year = int(values[0])
            if len(values[3]) != 5:
                raise ValueError(f"Invalid HCPCS code at source line {line_number}: {values[3]!r}")

            # Field 17 is the QPP indicator. CMS describes the 2027 file as
            # containing two rows per code distinguished by that indicator.
            yield (
                values[3],                         # procedure_code / field 4
                values[1],                         # A/B MAC number / field 2
                values[2],                         # locality / field 3
                values[4],                         # modifier / field 5
                year,                              # file year / field 1
                date(year, 1, 1),                  # file-year effective date
                "N",                               # not a CLFS indicator; required by existing table
                decimal_value(values[5], 6, line_number),  # non-facility price
                decimal_value(values[6], 7, line_number),  # facility price
                values[7],                         # PFS field 8
                "",                                # no descriptor is present in PFALL27A
                None,
                None,
                source.name,
                "PFS",
                values[16],                        # QPP indicator / field 17
                json.dumps(values, separators=(",", ":")),  # all 17 raw fields
            )


def verify_schema(cursor) -> None:
    cursor.execute(f"SHOW COLUMNS FROM {TABLE_NAME}")
    columns = {row[0] for row in cursor.fetchall()}
    required = {"fee_schedule_program", "pfs_qpp_indicator", "pfs_source_fields"}
    missing = required - columns
    if missing:
        raise RuntimeError(
            "The existing table has not been extended for PFS data. "
            "Run extend_cms_table_for_pfs.sql first. Missing: " + ", ".join(sorted(missing))
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Load PFALL27A into the existing CMS MySQL table.")
    parser.add_argument("--source", required=True, help="Path to PFALL27A.txt")
    parser.add_argument(
        "--skip-records", type=int, default=0,
        help="Skip this many valid PFS records; use only to resume an interrupted load.",
    )
    parser.add_argument("--host", default=os.getenv("MYSQL_HOST", "localhost"))
    parser.add_argument("--port", type=int, default=int(os.getenv("MYSQL_PORT", "3306")))
    parser.add_argument("--database", default=os.getenv("MYSQL_DATABASE", "cms_data"))
    parser.add_argument("--user", default=os.getenv("MYSQL_USER"))
    parser.add_argument("--password", default=os.getenv("MYSQL_PASSWORD"))
    args = parser.parse_args()

    if not args.user or not args.password:
        parser.error("Provide --user and --password, or set MYSQL_USER and MYSQL_PASSWORD.")

    try:
        import mysql.connector
    except ImportError as exc:
        raise SystemExit("Install the MySQL driver first: python -m pip install mysql-connector-python") from exc

    connection = mysql.connector.connect(
        host=args.host, port=args.port, database=args.database,
        user=args.user, password=args.password,
    )
    loaded = 0
    try:
        with connection.cursor() as cursor:
            verify_schema(cursor)
            batch = []
            for record in pfs_records(Path(args.source), args.skip_records):
                batch.append(record)
                if len(batch) == BATCH_SIZE:
                    cursor.executemany(UPSERT_SQL, batch)
                    connection.commit()
                    loaded += len(batch)
                    print(f"Loaded {loaded:,} PFS rows...")
                    batch.clear()
            if batch:
                cursor.executemany(UPSERT_SQL, batch)
                connection.commit()
                loaded += len(batch)
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

    print(f"Loaded or updated {loaded:,} PFS rows in the existing {TABLE_NAME} table.")


if __name__ == "__main__":
    main()
