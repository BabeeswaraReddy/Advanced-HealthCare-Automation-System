-- Extends the EXISTING cms_data.cms_clfs_fee_schedule table for the
-- 2027 Physician Fee Schedule (PFALL27A) file.  It does not create a table.
-- Run upgrade_clfs_mysql_table.sql first if your table does not yet contain
-- the CLFS preprocessing columns.

ALTER TABLE cms_data.cms_clfs_fee_schedule
    ADD COLUMN fee_schedule_program ENUM('CLFS', 'PFS') NOT NULL DEFAULT 'CLFS' AFTER loaded_at,
    ADD COLUMN pfs_qpp_indicator CHAR(1) NOT NULL DEFAULT '' AFTER fee_schedule_program,
    ADD COLUMN pfs_source_fields JSON NULL AFTER pfs_qpp_indicator;

ALTER TABLE cms_data.cms_clfs_fee_schedule
    DROP PRIMARY KEY,
    ADD PRIMARY KEY (
        procedure_code,
        mdcr_carrier_id,
        mdcr_fee_schd_id,
        pcd_modifier,
        procedure_fee_year,
        effective_date,
        fee_schedule_program,
        pfs_qpp_indicator
    );
