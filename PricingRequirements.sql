-- Requirements extracted from Physician Clinical DME Anesthesia Pricing E2E (1).docx
-- SQL Server compatible schema
CREATE TABLE dbo.PricingRequirements (
    RequirementID VARCHAR(12) NOT NULL PRIMARY KEY,
    Area NVARCHAR(100) NOT NULL,
    RequirementText NVARCHAR(MAX) NOT NULL
);

INSERT INTO dbo.PricingRequirements (RequirementID, Area, RequirementText)
VALUES
    ('REQ-001', 'Pricing domains', 'Support Physician/Clinical (PFS), DME/DMEPOS, and Anesthesia as distinct pricing domains with their own input data, formulas, and DB2 table families.'),
    ('REQ-002', 'PFS inputs', 'Use the CMS PPRRVU/RVU file and GPCI file; obtain the Physician Conversion Factor (CF) for the applicable year.'),
    ('REQ-003', 'PFS calculation', 'Calculate allowed amount as (Work RVU ? Work GPCI + PE RVU ? PE GPCI + MP RVU ? MP GPCI) ? Physician CF.'),
    ('REQ-004', 'PFS geography', 'Apply Work, Practice Expense (PE), and Malpractice (MP) GPCIs for the service locality.'),
    ('REQ-005', 'Clinical/ancillary fees', 'Price clinical lab and other fee-schedule-priced ancillary codes, including OBRA 93 items and CLFS, using the simpler flat-fee model; validate these separately from RVU-priced services.'),
    ('REQ-006', 'DME inputs and keying', 'Use the directly published CMS dollar amount per HCPCS code. Resolve prices by Medicare Carrier ID plus Fee Schedule ID for carrier/area-priced items (DME26-C structure), or by state for state-priced items.'),
    ('REQ-007', 'DME adjustments', 'For applicable state-priced DME items, layer Rural ZIP and Former Competitive Bidding Area (CBA) adjustments on top of state allowance rules.'),
    ('REQ-008', 'DME validation', 'Reconcile each quarter?s DME prices against the prior quarter within an expected tolerance; DME validation is rate reconciliation rather than formula verification.'),
    ('REQ-009', 'Anesthesia inputs', 'Use fixed base units by anesthesia CPT code, time units derived from anesthesia time reported on the claim, and the locality-adjusted anesthesia CF.'),
    ('REQ-010', 'Anesthesia calculation', 'Calculate allowed amount as (Base Units + Time Units) ? Locality-Adjusted Anesthesia CF.'),
    ('REQ-011', 'Anesthesia CF selection', 'Support Qualifying and Non-Qualifying APM national CF variants and select the applicable variant based on the billing provider?s MACRA participation track.'),
    ('REQ-012', 'Anesthesia workbook', 'Maintain both rates and shares tabs in the anesthesia workbook; the CF reflects anesthesia-specific GPCI shares.'),
    ('REQ-013', 'CMS download', 'Download each domain?s source from its authoritative CMS source: DMEPOS Fee Schedule page for DME, Anesthesiologists Information Center for anesthesia, and Physician Fee Schedule page for PFS/RVU/GPCI.'),
    ('REQ-014', 'Documentation review', 'Before processing source data, review the accompanying documentation for record-layout or methodology changes: DMEREAD/DMEBACK for DME, workbook header notes for anesthesia, and RVU file layout documentation for PFS.'),
    ('REQ-015', 'Raw file review', 'Spot-check each raw delimited text or Excel source for row counts, date stamps, and structural integrity.'),
    ('REQ-016', 'DB2 staging', 'Batch-load reviewed files into DB2 z/OS staging tables through the standard JCL/Control-M managed process.'),
    ('REQ-017', 'QMF validation', 'Use QMF Visual Query to inspect loaded rows in a results grid, filter and sort as needed, and reconcile against the prior period for unexpected changes before production promotion.'),
    ('REQ-018', 'Claim intake', 'Accept claim-line HCPCS/CPT code, modifier(s), place of service, billed units/time, and provider servicing locality/state for pricing.'),
    ('REQ-019', 'Domain routing', 'Classify each procedure code as physician/clinical professional service, DME/DMEPOS item, or anesthesia service, then route it to the matching pricing table set.'),
    ('REQ-020', 'Locality resolution', 'Resolve the servicing address to Medicare Carrier ID plus Fee Schedule ID for PFS/DME or to locality for anesthesia/PFS; include applicable Rural ZIP or Former CBA overrides.'),
    ('REQ-021', 'Rate lookup and calculation', 'Apply the PFS RVU ? GPCI ? CF calculation, direct DME published-rate lookup by applicable key, or anesthesia (base + time units) ? locality CF calculation.'),
    ('REQ-022', 'Modifiers and overrides', 'Apply procedure modifiers, effective-dated overrides, and provider-level adjustments (including debarment holds) against the base rate.'),
    ('REQ-023', 'Allowed and paid amounts', 'Return the final priced allowed amount to the adjudication engine; apply benefit-plan deductible, coinsurance, and cost-share logic to determine the paid amount.'),
    ('REQ-024', 'Audit trail', 'Retain the pricing year and specific fee-schedule release/file version or date used for each priced claim to support SOC1 and other audit reconciliation to the CMS source.'),
    ('REQ-025', 'PFS special adjustments', 'Account for site-of-service and multiple-procedure special adjustments.'),
    ('REQ-026', 'DME release and adjustments', 'Support quarterly DME releases (January, April, July, and October), Rural ZIP adjustments, and Former CBA adjustments.'),
    ('REQ-027', 'Anesthesia release cadence', 'Support annual anesthesia releases and allow for possible mid-year updates.'),
    ('REQ-028', 'PFS release cadence', 'Support quarterly/annual PFS release files (PFREV).');
