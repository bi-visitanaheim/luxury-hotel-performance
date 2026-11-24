# Builds the Garden Grove luxury/upscale hotel dataset from the full-field CoStar export.
import sys, json, math, pandas as pd
src = sys.argv[1]; out = sys.argv[2]
df = pd.read_excel(src)
d = df[(df.Period >= '2023-11-01') & (df.Period <= '2026-10-31')].copy()
# Left out on purpose:
#  - Disneyland "Luxury" and "Upper Upscale" on their own: Luxury is a single property in this
#    submarket, and Upper Upscale beside "Luxury & Upper Upscale" would reveal it by subtraction.
#  - Anaheim "Luxury" (empty) and Anaheim "Upper Upscale" (identical to Anaheim "Luxury & Upper Upscale").
drop = {('Disneyland', 'Luxury'), ('Disneyland', 'Upper Upscale'), ('Anaheim', 'Luxury'), ('Anaheim', 'Upper Upscale')}
d = d[[(s, t) not in drop for s, t in zip(d.Submarket, d.Slice)]]
def yr(p):
    if p < pd.Timestamp('2024-11-01'): return 'Nov 2023-Oct 2024'
    if p < pd.Timestamp('2025-11-01'): return 'Nov 2024-Oct 2025'
    return 'Nov 2025-Oct 2026'
def num(v, scale=1, nd=2):
    if v is None or (isinstance(v, float) and math.isnan(v)): return None
    return round(float(v) * scale, nd)
F = {  # output field: (CoStar column, scale, decimals)
    'adr': ('ADR', 1, 2), 'occupancy': ('Occupancy', 100, 2), 'revpar': ('RevPAR', 1, 2),
    'demand': ('Demand', 1, 0), 'supply': ('Supply', 1, 0), 'revenue': ('Revenue', 1, 2),
    'adr_chg': ('ADR Chg (YOY)', 100, 2), 'occupancy_chg': ('Occupancy Chg (YOY)', 100, 2),
    'revpar_chg': ('RevPAR Chg (YOY)', 100, 2), 'revenue_chg': ('Revenue Chg (YOY)', 100, 2),
    'demand_chg': ('Demand Chg (YOY)', 100, 2),
    'ytd_adr': ('YTD ADR', 1, 2), 'ytd_adr_chg': ('YTD ADR Chg', 100, 2),
    'ytd_occupancy': ('YTD Occupancy', 100, 2), 'ytd_occupancy_chg': ('YTD Occupancy Chg', 100, 2),
    'ytd_revpar': ('YTD RevPAR', 1, 2), 'ytd_revpar_chg': ('YTD RevPAR Chg', 100, 2),
    'ytd_revenue': ('YTD Revenue', 1, 2), 'ytd_revenue_chg': ('YTD Revenue Chg', 100, 2),
    'mo12_revpar': ('12 Mo RevPAR', 1, 2), 'mo12_revpar_chg': ('12 Mo RevPAR Chg', 100, 2),
    'hotels': ('Existing Buildings', 1, 0), 'rooms': ('Inventory Rooms', 1, 0),
    'hotels_uc': ('Under Construction Buildings', 1, 0), 'rooms_uc': ('Under Construction Rooms', 1, 0),
    'rooms_opened_12mo': ('12 Mo Opened Rooms', 1, 0),
    'sales_volume_12mo': ('12 Mo Sales Volume', 1, 0), 'transactions_12mo': ('12 Mo Transactions', 1, 0),
    'sale_price_room': ('Market Sale Price/Room', 1, 0), 'sale_price_room_growth': ('Market Sale Price/Room Growth', 100, 2),
    'cap_rate': ('Market Cap Rate', 100, 2), 'asset_value': ('Asset Value', 1, 0),
}
rows = []
for _, r in d.sort_values(['Submarket', 'Slice', 'Period']).iterrows():
    row = {'month': r.Period.strftime('%Y-%m'), 'year': yr(r.Period), 'submarket': r.Submarket,
           'tier': r.Slice, 'series': f"{r.Submarket} | {r.Slice}"}
    for k, (c, s, n) in F.items():
        row[k] = num(r[c], s, n)
    rows.append(row)
code = open(__file__).read()
meta = [
    {'label': 'build_costar_v2.py', 'value': code, 'type': 'code', 'lang': 'python'},
    {'label': 'Input', 'value': 'CoStar Analytic Export, all fields (DataExport_22.xlsx), last processed month 10/31/2026, constant current USD, Base Case'},
    {'label': 'Window', 'value': 'Nov 2023 to Oct 2026 actuals (Nov 2023-Oct 2024 is the comparison year); forecast months after Oct 2026 are not included'},
]
json.dump({'rows': rows, 'meta': meta}, open(out, 'w'))
print(len(rows))
