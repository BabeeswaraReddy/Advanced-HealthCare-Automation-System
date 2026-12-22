-- Run this ONCE only if you already created the earlier, eight-column version
-- of cms_data.cms_clfs_fee_schedule. It preserves the rows already loaded.

ALTER TABLE cms_data.cms_clfs_fee_schedule
    ADD COLUMN effective_date DATE NOT NULL DEFAULT '2026-01-01' AFTER procedure_fee_year,
    ADD COLUMN pricing_indicator CHAR(1) NOT NULL DEFAULT 'N' AFTER effective_date,
    ADD COLUMN short_description VARCHAR(255) NOT NULL DEFAULT '' AFTER fee_schd_type_code,
    ADD COLUMN long_description TEXT NULL AFTER short_description,
    ADD COLUMN extended_long_description TEXT NULL AFTER long_description,
    ADD COLUMN source_file VARCHAR(255) NOT NULL DEFAULT 'PUF_CLFS_CY2026_Q4V1.txt' AFTER extended_long_description,
    ADD COLUMN loaded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP AFTER source_file;

ALTER TABLE cms_data.cms_clfs_fee_schedule
    DROP PRIMARY KEY,
    ADD PRIMARY KEY (
        procedure_code,
        mdcr_carrier_id,
        mdcr_fee_schd_id,
        pcd_modifier,
        procedure_fee_year,
        effective_date
    );
