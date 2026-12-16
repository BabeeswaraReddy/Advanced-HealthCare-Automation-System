-- Run this entire script in your Bunny@localhost:3306 MySQL Workbench connection.
-- Change cms_data below if you prefer a different database name.

CREATE DATABASE IF NOT EXISTS cms_data
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

-- The database-qualified name avoids relying on MySQL Workbench's
-- "set current schema" UI action.
CREATE TABLE IF NOT EXISTS cms_data.cms_clfs_fee_schedule (
    procedure_code       VARCHAR(5)  NOT NULL,
    mdcr_carrier_id      VARCHAR(5)  NOT NULL,
    mdcr_fee_schd_id     VARCHAR(2)  NOT NULL,
    pcd_modifier         VARCHAR(2)  NOT NULL DEFAULT '',
    procedure_fee_year   SMALLINT UNSIGNED NOT NULL,
    effective_date       DATE        NOT NULL,
    pricing_indicator    CHAR(1)     NOT NULL,
    fee_schd_price       DECIMAL(10,2) NOT NULL,
    pos_fee_schd_price   DECIMAL(10,2) NOT NULL,
    fee_schd_type_code   CHAR(1)     NOT NULL,
    short_description    VARCHAR(255) NOT NULL,
    long_description     TEXT NULL,
    extended_long_description TEXT NULL,
    source_file          VARCHAR(255) NOT NULL,
    loaded_at            TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fee_schedule_program ENUM('CLFS', 'PFS') NOT NULL DEFAULT 'CLFS',
    pfs_qpp_indicator    CHAR(1) NOT NULL DEFAULT '',
    pfs_source_fields    JSON NULL,

    PRIMARY KEY (
        procedure_code,
        mdcr_carrier_id,
        mdcr_fee_schd_id,
        pcd_modifier,
        procedure_fee_year,
        effective_date,
        fee_schedule_program,
        pfs_qpp_indicator
    ),
    KEY ix_clfs_carrier_schedule (mdcr_carrier_id, mdcr_fee_schd_id, procedure_fee_year),
    CONSTRAINT ck_clfs_prices_nonnegative CHECK (
        fee_schd_price >= 0 AND pos_fee_schd_price >= 0
    ),
    CONSTRAINT ck_clfs_indicator CHECK (pricing_indicator IN ('N', 'L'))
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci;
