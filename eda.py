import pandas as pd, duckdb, json, numpy as np
pd.set_option('display.width', 200)
pd.set_option('display.max_columns', 50)

D = '/home/pavan/Pictures/sumith/dataset/'
o = pd.read_csv(D + 'orders.csv', dtype=str)
c = pd.read_csv(D + 'customers.csv')
e = pd.read_csv(D + 'experiment_assignment.csv')
s = pd.read_csv(D + 'stores.csv')
r = pd.read_csv(D + 'riders.csv')

print('ORDERS shape', o.shape)
print(o.head(10).to_string())
print('\nNULLS:\n', o.isna().sum())
for col in ['source_system','status','city','is_test','promo_code']:
    print('\n', col, '\n', o[col].value_counts(dropna=False).head(30))
print('\nunique order_id', o.order_id.nunique(), 'rows', len(o))
print('distinct order rows', o.drop_duplicates().shape[0])
print('exact duplicate rows', o.duplicated().sum())
print('duplicate order_id rows', o.order_id.duplicated().sum())
print('\ncreated_at sample by source_system:')
for ss, g in o.groupby('source_system'):
    print(ss, len(g), g.created_at.head(3).tolist(), g.created_at.tail(2).tolist())

# timestamp formats
ts = o.created_at
print('\nts ends with Z:', ts.str.endswith('Z').sum())
print('ts has T:', ts.str.contains('T').sum())
print('ts has space:', ts.str.contains(' ').sum())
print('ts has +:', ts.str.contains(r'\+').sum())
print('ts length counts:', ts.str.len().value_counts())

# numeric conversions
numcols = ['gmv','discount','delivery_fee','promised_minutes','delivered_minutes']
for col in numcols:
    v = pd.to_numeric(o[col], errors='coerce')
    print(col, 'non-numeric', v.isna().sum(), 'min', v.min(), 'max', v.max(), 'neg', (v<0).sum(), 'zero', (v==0).sum())
print('is_test values', o.is_test.value_counts(dropna=False))
print('customers', c.shape, c.city.value_counts(), 'signup range', c.signup_date.min(), c.signup_date.max())
print('experiment', e.shape, e.experiment_group.value_counts(), 'assigned_at', e.assigned_at.value_counts())
print('stores', s.shape, s.night_enabled.value_counts())
print('riders', r.shape, r.city.value_counts())
print('\nstatus vs negative gmv:')
o['gmv_n'] = pd.to_numeric(o.gmv)
print(pd.crosstab(o.status, o.gmv_n < 0))
print('\npromo counts', o.promo_code.value_counts(dropna=False).head(20))
