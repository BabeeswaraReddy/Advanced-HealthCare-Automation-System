import pandas as pd
import mysql.connector

df = pd.read_excel("Project_Data.xlsx", header=5)
df = df.dropna(how='all')

# Fill empty values - because table columns are NOT NULL
df['MOD'] = df['MOD'].fillna('').astype(str).str[:2]
df['INDICATOR'] = df['INDICATOR'].fillna('N').astype(str).str[:1]
df['RATE'] = df['RATE'].fillna(0)
df['SHORTDESC'] = df['SHORTDESC'].fillna('').astype(str)
df['EFF_DATE'] = pd.to_datetime(df['EFF_DATE'], errors='coerce').fillna(pd.Timestamp('2026-01-01'))

new_df = pd.DataFrame()
new_df['procedure_code'] = df['HCPCS'].astype(str).str[:5]
new_df['mdcr_carrier_id'] = '00000'  # 5 chars, Primary Key
new_df['mdcr_fee_schd_id'] = '00'    # 2 chars
new_df['pcd_modifier'] = df['MOD']
new_df['procedure_fee_year'] = df['YEAR']
new_df['YEAR'] = df['YEAR']
new_df['effective_date'] = df['EFF_DATE'].dt.date
new_df['pricing_indicator'] = df['INDICATOR']
new_df['fee_schd_price'] = df['RATE']
new_df['pos_fee_schd_price'] = df['RATE']
new_df['fee_schd_type_code'] = 'C'  # 1 char - CLFS
new_df['short_description'] = df['SHORTDESC']
new_df['long_description'] = df['SHORTDESC']
new_df['extended_long_description'] = None
new_df['source_file'] = 'PUF_CLFS_CY2026_Q4V1.txt'
new_df['fee_schedule_program'] = 'CLFS'
new_df['pfs_qpp_indicator'] = 'N'  # 1 char
new_df['pfs_source_fields'] = '{}'

print(f"Rows: {len(new_df)}")

conn = mysql.connector.connect(host="localhost", user="Bunny", password="Bunny@2005", database="cms_data")
cursor = conn.cursor()
cursor.execute("DELETE FROM cms_clfs_fee_schedule WHERE procedure_fee_year = 2026")

cols = ",".join([f"`{c}`" for c in new_df.columns])
placeholders = ",".join(["%s"] * len(new_df.columns))
sql = f"INSERT INTO cms_clfs_fee_schedule ({cols}) VALUES ({placeholders})"

for row in new_df.values.tolist():
    clean_row = [None if pd.isna(x) else x for x in row]
    cursor.execute(sql, clean_row)

conn.commit()
print(f"Loaded {len(new_df)} rows into cms_clfs_fee_schedule")
cursor.close()
conn.close()