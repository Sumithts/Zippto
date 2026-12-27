import pandas as pd, numpy as np
pd.set_option('display.width',240)
D='/home/pavan/Pictures/sumith/dataset/'
o=pd.read_csv(D+'orders.csv')
cm={'bengaluru':'Bengaluru','bangalore':'Bengaluru','blr':'Bengaluru','mumbai':'Mumbai','bombay':'Mumbai','gurugram':'Gurugram','gurgaon':'Gurugram','hyderabad':'Hyderabad','hyd':'Hyderabad'}
o['city_clean']=o.city.str.strip().str.lower().map(cm).fillna(o.city.str.strip())
print('unmapped', o.city_clean.isna().sum())
tu=pd.to_datetime(o.created_at, format='%Y-%m-%dT%H:%M:%SZ', errors='coerce')
ti=pd.to_datetime(o.created_at, format='%Y-%m-%d %H:%M:%S', errors='coerce')
o['ist_ts']=tu.dt.tz_localize('UTC').dt.tz_convert('Asia/Kolkata').dt.tz_localize(None).fillna(ti)
cols=['order_id','customer_id','store_id','city_clean','ist_ts','status','gmv','discount','delivery_fee','promo_code','promised_minutes','delivered_minutes','is_test']
norm=o[cols]
print('normalize drop_duplicates removed:', len(norm)-len(norm.drop_duplicates()), 'unique ids', o.order_id.nunique())
dd = norm.drop_duplicates()
print('order_id duplicated after canonical normalization:', dd.order_id.duplicated().sum())
cl = dd[(dd.status=='DELIVERED') & (~dd.is_test)]
print('cleaned delivered all weeks:', len(cl))
print('unique order_ids delivered', cl.order_id.nunique())
sl = cl[cl.ist_ts>=pd.Timestamp('2026-09-28')]
print('since launch', len(sl), 'night', sl.ist_ts.dt.hour.between(0,3).sum())
print('max ist_ts cleaned delivered', cl.ist_ts.max(), 'min', cl.ist_ts.min())
print('night orders on 2026-11-23', ((cl.ist_ts>=pd.Timestamp('2026-11-23'))&(cl.ist_ts.dt.hour<=3)).sum())
print('orders on 2026-11-23', (cl.ist_ts>=pd.Timestamp('2026-11-23')).sum())
