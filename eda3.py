import pandas as pd, numpy as np
pd.set_option('display.width',240); pd.set_option('display.max_columns',50)
D='/home/pavan/Pictures/sumith/dataset/'
o=pd.read_csv(D+'orders.csv')
dup=o[o.order_id.duplicated(keep=False)]
print('exact duplicate extra rows by source_system:')
ex = o[o.duplicated(keep='last')]
print(ex.source_system.value_counts())
print('dup pair source systems:', dup.groupby('order_id').source_system.apply(lambda x: '+'.join(sorted(x))).value_counts())
print('dup pair statuses:', dup.groupby('order_id').status.apply(lambda x: '+'.join(sorted(x))).value_counts())
print('dup pair is_test:', dup.groupby('order_id').is_test.apply(lambda x: '+'.join(sorted(x.astype(str)))).value_counts())

# refunds linkage
ref = o[o.status=='REFUNDED']
others = o[o.status!='REFUNDED']
print('\nrefund order_id in other rows:', ref.order_id.isin(others.order_id).sum())
print('refund order_id patterns', ref.order_id.head(10).tolist())
# try matching customer_id + abs(gmv) + created_at?
print('refund sample:')
print(ref.head(6).to_string())
# check if negative rows have same timestamp as an existing order of same customer
m = ref.merge(others, on=['customer_id','created_at'], how='inner', suffixes=('_ref','_oth'))
print('refund matches on customer+created_at', len(m))
print(m[['order_id_ref','order_id_oth','gmv_ref','gmv_oth','status']].head())

# Which timestamps are around midnight UTC vs IST
o['is_utc']=o.created_at.str.endswith('Z')
ts_utc = pd.to_datetime(o.created_at, format='%Y-%m-%dT%H:%M:%SZ', errors='coerce')
ts_ist = pd.to_datetime(o.created_at, format='%Y-%m-%d %H:%M:%S', errors='coerce')
# as stamped (naive) hour
naive = pd.to_datetime(o.created_at.str.replace('T',' ').str.replace('Z',''), errors='coerce')
print('\nnaive hour 0-3 by is_utc:\n', pd.crosstab(naive.dt.hour.between(0,3), o.is_utc))
# after proper conversion to IST
ist = ts_utc.dt.tz_localize('UTC').dt.tz_convert('Asia/Kolkata').dt.tz_localize(None).fillna(ts_ist)
print('converted IST hour 0-3 by is_utc:\n', pd.crosstab(ist.dt.hour.between(0,3), o.is_utc))
print('shifted into night after UTC->IST:', ((ist.dt.hour.between(0,3)) & (~naive.dt.hour.between(0,3)) & (o.is_utc)).sum())
print('shifted out of night:', ((~ist.dt.hour.between(0,3)) & (naive.dt.hour.between(0,3)) & (o.is_utc)).sum())
print('date range naive', naive.min(), naive.max(), 'ist', ist.min(), ist.max())
