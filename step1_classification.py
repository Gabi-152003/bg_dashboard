"""
WHU - Data Driven Entrepreneurship: Individual Assignment Step 1
================================================================
Dataset: Bulgaria (BG) - Company employee data 2017-2024
Task: Compute 50 variables (5 years × 10 categories) for each company

Variables per year (2020-2024):
  1. Growth YYYY         – % employee growth (year-over-year, decimal)
  2. aagr YYYY           – Annualised Average Growth Rate (3-year, %)
  3. Scaler YYYY
  4. HighGrowthFirm YYYY
  5. ConsistentHighGrowthFirm YYYY
  6. VeryHighGrowthFirm YYYY
  7. Gazelle YYYY
  8. Mature YYYY
  9. Scaleup YYYY
  10. Superstar YYYY
"""

import pandas as pd
import numpy as np

# =============================================================================
# 1. LOAD DATA
# =============================================================================
INPUT_FILE = "BG.xlsx"
OUTPUT_FILE = "BG_with_variables.xlsx"

df = pd.read_excel(INPUT_FILE)
df.columns = df.columns.str.replace('\n', ' ')

emp_year_cols = {y: f'Number of employees {y}' for y in range(2017, 2025)}
print(f"Loaded: {df.shape[0]:,} companies")

# =============================================================================
# 2. ANNUAL EMPLOYEE GROWTH (decimal, 'n.a.' if missing or start==0)
# =============================================================================
def compute_growth(data, col_end, col_start):
    result = []
    for i in range(len(data)):
        ve = data[col_end].iloc[i]
        vs = data[col_start].iloc[i]
        if ve == 'n.a.' or vs == 'n.a.':
            result.append('n.a.')
        else:
            try:
                end = int(ve); start = int(vs)
                if start == 0:
                    result.append('n.a.')
                else:
                    result.append((end - start) / start)
            except:
                result.append('n.a.')
    return result

# 2018 & 2019 are helpers for 3-year windows
growth_pairs = [
    (2018, 2017, '_Growth 2018'),
    (2019, 2018, '_Growth 2019'),
    (2020, 2019, 'Growth 2020'),
    (2021, 2020, 'Growth 2021'),
    (2022, 2021, 'Growth 2022'),
    (2023, 2022, 'Growth 2023'),
    (2024, 2023, 'Growth 2024'),
]
for y_end, y_start, name in growth_pairs:
    df[name] = compute_growth(df, emp_year_cols[y_end], emp_year_cols[y_start])
print("Growth 2020-2024 created")

# =============================================================================
# 3. ANNUALISED AVERAGE GROWTH RATE (AAGR)
#    Formula: ((emp_end / emp_start)^(1/3) - 1) * 100
#    Returns 'n.a.' if missing or emp_start < 10
# =============================================================================
def compute_aagr(data, col_end, col_start, years=3):
    result = []
    for i in range(len(data)):
        ve = data[col_end].iloc[i]
        vs = data[col_start].iloc[i]
        if ve == 'n.a.' or vs == 'n.a.':
            result.append('n.a.')
        else:
            try:
                end = int(ve); start = int(vs)
                if start < 10:
                    result.append('n.a.')
                else:
                    result.append(((end / start) ** (1 / years) - 1) * 100)
            except:
                result.append('n.a.')
    return result

aagr_pairs = [
    (2020, 2017), (2021, 2018), (2022, 2019), (2023, 2020), (2024, 2021)
]
for y_end, y_start in aagr_pairs:
    df[f'aagr {y_end}'] = compute_aagr(df, emp_year_cols[y_end], emp_year_cols[y_start])
print("aagr 2020-2024 created")

# =============================================================================
# 4. CLASSIFICATION DUMMIES
#    All set to 'n.a.' if any input is missing or emp_start < 10
# =============================================================================
for fy in [2020, 2021, 2022, 2023, 2024]:
    aagr_col = f'aagr {fy}'
    g_cols = [
        f'_Growth {fy-2}' if fy-2 < 2020 else f'Growth {fy-2}',
        f'_Growth {fy-1}' if fy-1 < 2020 else f'Growth {fy-1}',
        f'Growth {fy}'
    ]
    emp_start_col = emp_year_cols[fy - 3]

    scalers, hgfs, cons_hgfs, very_hgfs = [], [], [], []
    gazelles, matures, scaleups, superstars = [], [], [], []

    for i in range(len(df)):
        aagr = df[aagr_col].iloc[i]
        emp_s = df[emp_start_col].iloc[i]
        fy_val = df['Founded Year'].iloc[i]
        g_vals = [df[gc].iloc[i] for gc in g_cols]

        age = (fy - int(fy_val)) if not pd.isna(fy_val) else 'n.a.'

        # Any missing -> all n.a.
        if aagr == 'n.a.' or emp_s == 'n.a.' or age == 'n.a.' or any(v == 'n.a.' for v in g_vals):
            for lst in [scalers, hgfs, cons_hgfs, very_hgfs, gazelles, matures, scaleups, superstars]:
                lst.append('n.a.')
            continue

        try:
            emp_s_int = int(emp_s)
        except:
            for lst in [scalers, hgfs, cons_hgfs, very_hgfs, gazelles, matures, scaleups, superstars]:
                lst.append('n.a.')
            continue

        if emp_s_int < 10:
            for lst in [scalers, hgfs, cons_hgfs, very_hgfs, gazelles, matures, scaleups, superstars]:
                lst.append('n.a.')
            continue

        aagr_f = float(aagr)
        g_floats = [float(v) for v in g_vals]
        age_i = int(age)

        scaler   = 1 if aagr_f > 10 else 0
        hgf      = 1 if aagr_f > 20 else 0
        cons_hgf = 1 if (hgf == 1 and sum(g > 0.2 for g in g_floats) >= 2) else 0
        very_hgf = 1 if (hgf == 1 and sum(g > 0.4 for g in g_floats) >= 2) else 0
        gazelle  = 1 if (cons_hgf == 1 and age_i <= 10) else 0
        mature   = 1 if (cons_hgf == 1 and age_i > 10) else 0
        scaleup  = 1 if (very_hgf == 1 and age_i <= 10) else 0
        superstar= 1 if (very_hgf == 1 and age_i > 10) else 0

        scalers.append(scaler);     hgfs.append(hgf)
        cons_hgfs.append(cons_hgf); very_hgfs.append(very_hgf)
        gazelles.append(gazelle);   matures.append(mature)
        scaleups.append(scaleup);   superstars.append(superstar)

    df[f'Scaler {fy}']                     = scalers
    df[f'HighGrowthFirm {fy}']             = hgfs
    df[f'ConsistentHighGrowthFirm {fy}']   = cons_hgfs
    df[f'VeryHighGrowthFirm {fy}']         = very_hgfs
    df[f'Gazelle {fy}']                    = gazelles
    df[f'Mature {fy}']                     = matures
    df[f'Scaleup {fy}']                    = scaleups
    df[f'Superstar {fy}']                  = superstars

    print(f"Classifications {fy} done")

# =============================================================================
# 5. CLEAN UP & SAVE
# =============================================================================
df.drop(columns=['_Growth 2018', '_Growth 2019'], inplace=True, errors='ignore')

# Verify 50 variables
all_50 = []
for yr in [2020, 2021, 2022, 2023, 2024]:
    all_50 += [f'Growth {yr}', f'aagr {yr}',
               f'Scaler {yr}', f'HighGrowthFirm {yr}',
               f'ConsistentHighGrowthFirm {yr}', f'VeryHighGrowthFirm {yr}',
               f'Gazelle {yr}', f'Mature {yr}', f'Scaleup {yr}', f'Superstar {yr}']

assert len(all_50) == 50
assert all(v in df.columns for v in all_50), "Some variables missing!"

df.to_excel(OUTPUT_FILE, index=False)
print(f"\nSaved: {OUTPUT_FILE}")
print(f"Shape: {df.shape[0]:,} rows x {df.shape[1]} columns (20 original + 50 new)")

# =============================================================================
# 6. SUMMARY
# =============================================================================
categories = ['Scaler', 'HighGrowthFirm', 'ConsistentHighGrowthFirm',
              'VeryHighGrowthFirm', 'Gazelle', 'Mature', 'Scaleup', 'Superstar']

print("\n" + "=" * 60)
print("CLASSIFICATION COUNTS PER YEAR")
print("=" * 60)
for yr in [2020, 2021, 2022, 2023, 2024]:
    print(f"\n{yr}:")
    for cat in categories:
        col = f'{cat} {yr}'
        n_ones = (df[col] == 1).sum()
        n_valid = ((df[col] == 1) | (df[col] == 0)).sum()
        pct = round(n_ones / n_valid * 100, 2) if n_valid > 0 else 0
        print(f"  {cat:35s} {n_ones:>5,} ({pct}%)")
