import pandas as pd, numpy as np, json
pd.set_option('display.width',240); pd.set_option('display.max_columns',50)
D='/home/pavan/Pictures/sumith/dataset/'
o=pd.read_csv(D+'orders.csv'); e=pd.read_csv(D+'experiment_assignment.csv'); s=pd.read_csv(D+'stores.csv')

# canonicalize
citymap={'Bengaluru':'Bengaluru','bengaluru':'Bengaluru','bengaluru ':'Bengaluru','Bangalore':'Bengaluru','BLR':'Bengaluru',
'Mumbai':'Mumbai','mumbai':'Mumbai','Bombay':'Mumbai',
'Gurugram':'Gurugram','gurugram':'Gurugram','Gurgaon':'Gurugram',
'Hyderabad':'Hyderabad','hyderabad':'Hyderabad','Hyd':'Hyderabad'}
o['city_clean']=o.city.map(citymap)
print('unmapped city', o.city_clean.isna().sum())
o['is_utc']=o.created_at.str.endswith('Z')
tu=pd.to_datetime(o.created_at, format='%Y-%m-%dT%H:%M:%SZ', errors='coerce')
ti=pd.to_datetime(o.created_at, format='%Y-%m-%d %H:%M:%S', errors='coerce')
o['ist_ts']=tu.dt.tz_localize('UTC').dt.tz_convert('Asia/Kolkata').dt.tz_localize(None).fillna(ti)
o['hour']=o.ist_ts.dt.hour
o['night']=o.hour.between(0,3)
o['since_launch']=o.ist_ts>=pd.Timestamp('2026-09-28 00:00:00')

# test orders
t=o[o.is_test==True]
print('\nTEST orders:', len(t), 'unique ids', t.order_id.nunique(), 'customers in exp', t.customer_id.isin(e.customer_id).mean())
print(t.status.value_counts(), '\n', t.city.value_counts(), '\nsince_launch', t.since_launch.value_counts(), 'night', t.night.value_counts())

# dedupe by order_id: verify conflicting rows resolve identically after normalization
o['canon_key']=list(zip(o.order_id,o.customer_id,o.store_id,o.city_clean,o.ist_ts,o.status,o.gmv,o.discount,o.delivery_fee,o.promo_code,o.promised_minutes,o.delivered_minutes,o.is_test))
d=o.copy()
# prefer app row if available, but after normalization both identical? check
norm = o.drop(columns=['city','created_at','source_system','is_utc']).drop_duplicates()
print('\nrows before dedupe', len(o), 'after canonical drop_duplicates (excl city/ts/source)', len(norm), 'removed', len(o)-len(norm))
# check any order_id with >1 canonical row
print('order_ids with >1 canonical row:', (norm.order_id.duplicated()).sum())
# check exact duplicates breakdown
print('exact dup count', o.duplicated().sum())

# cleaned delivered
cl = norm[(norm.status=='DELIVERED') & (norm.is_test==False)].copy()
print('\ncleaned delivered', len(cl), 'unique ids', cl.order_id.nunique())
print('since_launch', cl.since_launch.sum(), 'night since launch', (cl.since_launch&cl.night).sum(), 'day since launch', (cl.since_launch&~cl.night).sum())
print('date range', cl.ist_ts.min(), cl.ist_ts.max())

# refund dedupe & linkage
ref = o[o.status=='REFUNDED'].copy()
ref['base']=ref.order_id.str.replace('-R$','',regex=True)
print('\nrefund rows', len(ref), 'unique refund ids', ref.order_id.nunique(), 'unique base', ref.base.nunique())
# check refund timestamp - base timestamp
bm = ref.merge(o[['order_id','ist_ts','gmv','city_clean','night','since_launch']], left_on='base', right_on='order_id', suffixes=('_r','_b'))
bm['delta_h']=(bm.ist_ts_r-bm.ist_ts_b).dt.total_seconds()/3600
print('delta hours', bm.delta_h.describe())
print('refund ratio', (-bm.gmv_r/bm.gmv_b).describe())
print('refund city match after clean:', (bm.city_clean_r==bm.city_clean_b).mean())
print('refund night vs base night crosstab:\n', pd.crosstab(bm.night_r, bm.night_b))
print('refund since_launch vs base:\n', pd.crosstab(bm.since_launch_r, bm.since_launch_b))
print('refund status/ratio for duplicates:', ref[ref.order_id.duplicated(keep=False)].head(4).to_string())

# delivery fee logic
cl2=cl.merge(e, on='customer_id', how='left')
print('\ndelivery fee by experiment_group, night (since launch):\n', pd.crosstab([cl2.loc[cl2.since_launch,'experiment_group'], cl2.loc[cl2.since_launch,'night']], cl2.loc[cl2.since_launch,'delivery_fee']))
print('\npromo by hour band since launch:\n', pd.crosstab(cl2.loc[cl2.since_launch,'hour'], cl2.loc[cl2.since_launch,'promo_code'], dropna=False).head(24))
