import pandas as pd, numpy as np, json
pd.set_option('display.width', 240); pd.set_option('display.max_columns', 50)
D='/home/pavan/Pictures/sumith/dataset/'
o=pd.read_csv(D+'orders.csv')
c=pd.read_csv(D+'customers.csv'); e=pd.read_csv(D+'experiment_assignment.csv'); s=pd.read_csv(D+'stores.csv')

# duplicates
dup_ids = o[o.order_id.duplicated(keep=False)].sort_values('order_id')
print('rows with duplicated order_id:', len(dup_ids), 'distinct ids', dup_ids.order_id.nunique())
print('exact dup extra rows:', o.duplicated().sum())
g = dup_ids.groupby('order_id')
print('group sizes', g.size().value_counts())
# check which columns differ within duplicate groups
for col in o.columns:
    ndiff = (g[col].nunique(dropna=False) > 1).sum()
    print('  col differing in groups:', col, ndiff)
print('\nsample dup groups:')
for oid in dup_ids.order_id.unique()[:4]:
    print(o[o.order_id==oid].to_string())

# UTC vs source_system
o['is_utc'] = o.created_at.str.endswith('Z')
print('\nUTC x source_system:\n', pd.crosstab(o.is_utc, o.source_system))

# city vs store/customer canonical
print('\ncity x store city mismatch:')
o2 = o.merge(s.rename(columns={'city':'store_city'}), on='store_id', how='left')
print(pd.crosstab(o2.city, o2.store_city))

# refunds linked?
ref = o[o.status=='REFUNDED']
deliv = o[o.status=='DELIVERED']
print('\nrefund order_ids in delivered:', ref.order_id.isin(deliv.order_id).mean(), 'unique refund ids', ref.order_id.nunique())
print('refund rows with duplicate order_id in refund set:', ref.order_id.duplicated().sum())
print('refund discount/fee/promo:', ref.discount.describe(), ref.delivery_fee.value_counts(), ref.promo_code.value_counts(dropna=False))
print('refund gmv vs matched delivered gmv:')
m = ref.merge(deliv[['order_id','gmv','city','created_at','customer_id','store_id']], on='order_id', suffixes=('_ref','_del'))
print('match count', len(m), 'gmv equal abs', np.isclose(-m.gmv_ref, m.gmv_del).mean())
print(m[['order_id','gmv_ref','gmv_del','created_at_ref','created_at_del']].head())

# delivered_minutes null by status
print('\ndelivered_minutes null by status:\n', pd.crosstab(o.status, o.delivered_minutes.isna()))
# cancelled gmv positive?
print('cancelled gmv desc', o[o.status=='CANCELLED'].gmv.describe())

# discount by promo
print('\ndiscount by promo:\n', o.groupby('promo_code', dropna=False)[['discount','delivery_fee','gmv']].agg(['count','mean','min','max']))
print('\ndelivery_fee value counts by status & is_test:\n', pd.crosstab([o.status,o.is_test], o.delivery_fee))
