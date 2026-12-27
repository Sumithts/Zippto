import pandas as pd, numpy as np
pd.set_option('display.width',240); pd.set_option('display.max_columns',50)
D='/home/pavan/Pictures/sumith/dataset/'
o=pd.read_csv(D+'orders.csv')
ref = o[o.status=='REFUNDED'].copy()
ref['base_id']=ref.order_id.str.replace('-R$','',regex=True)
oth = o[o.status!='REFUNDED'].copy()
oth['base_id']=oth.order_id
m = ref.merge(oth, on='base_id', how='left', suffixes=('_ref','_oth'))
print('refunds matched to base order:', m.order_id_oth.notna().mean(), 'unique matched base ids', m.base_id.nunique())
print('refund status of base:', m.status_oth.value_counts(dropna=False))
print('gmv relation:', np.isclose(-m.gmv_ref, m.gmv_oth).mean(), 'customer match', (m.customer_id_ref==m.customer_id_oth).mean(),
      'created_at match', (m.created_at_ref==m.created_at_oth).mean(), 'city match', (m.city_ref==m.city_oth).mean())
print(m[['order_id_ref','order_id_oth','gmv_ref','gmv_oth','created_at_ref','created_at_oth','city_ref','city_oth']].head(8).to_string())

o['is_utc']=o.created_at.str.endswith('Z')
ts_utc = pd.to_datetime(o.created_at, format='%Y-%m-%dT%H:%M:%SZ', errors='coerce')
ts_ist = pd.to_datetime(o.created_at, format='%Y-%m-%d %H:%M:%S', errors='coerce')
naive = pd.to_datetime(o.created_at.str.replace('T',' ').str.replace('Z',''), errors='coerce')
print('\nnaive hour 0-3 by is_utc:\n', pd.crosstab(naive.dt.hour.between(0,3), o.is_utc))
ist = ts_utc.dt.tz_localize('UTC').dt.tz_convert('Asia/Kolkata').dt.tz_localize(None).fillna(ts_ist)
print('converted IST hour 0-3 by is_utc:\n', pd.crosstab(ist.dt.hour.between(0,3), o.is_utc))
print('shifted INTO night after UTC->IST (UTC rows):', ((ist.dt.hour.between(0,3)) & (~naive.dt.hour.between(0,3)) & (o.is_utc)).sum())
print('shifted OUT of night (UTC rows):', ((~ist.dt.hour.between(0,3)) & (naive.dt.hour.between(0,3)) & (o.is_utc)).sum())
print('date range naive', naive.min(), naive.max(), 'ist', ist.min(), ist.max())
# check weeks
print('\nist week counts:\n', ist.dt.to_period('W').value_counts().sort_index().head(20))
# check delivery fee / free_delivery experiment
e=pd.read_csv(D+'experiment_assignment.csv')
o2 = o.merge(e, on='customer_id', how='left')
print('\nexperiment missing:', o2.experiment_group.isna().sum())
print('delivery fee by experiment_group for since-launch night orders:')
sl = ist >= pd.Timestamp('2026-09-28')
night = ist.dt.hour.between(0,3)
print(pd.crosstab([o2.loc[sl&night,'experiment_group'], o2.loc[sl&night,'status']], o2.loc[sl&night,'delivery_fee']))
