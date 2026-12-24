from pathlib import Path
import pandas as pd
import numpy as np
import sys
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'data/raw'
rng=np.random.default_rng(42)
s=pd.read_excel(sys.argv[1],sheet_name='Sheet1')
n=450000
# Resample whole source rows to preserve relationships between status and outcomes.
d=s.iloc[rng.integers(0,len(s),n)].reset_index(drop=True)
d.columns=[c.lower().replace(' ','_') for c in d.columns]
d['booking_id']=[f'B{i:07d}' for i in range(1,n+1)]
d['date']=pd.Timestamp('2024-01-01')+pd.to_timedelta(rng.integers(0,731,n),unit='D')
d.loc[0,'date']='2024-01-01'; d.loc[1,'date']='2025-12-31'
d['time']=d.time.astype(str)
vehicles=pd.DataFrame({'vehicle_type':sorted(s['Vehicle Type'].unique())}); vehicles.insert(0,'vehicle_id',[f'V{i:02d}' for i in range(1,len(vehicles)+1)])
locations=pd.DataFrame({'location_name':sorted(set(s['Pickup Location'])|set(s['Drop Location']))}); locations.insert(0,'location_id',[f'L{i:03d}' for i in range(1,len(locations)+1)])
customers=pd.DataFrame({'customer_id':sorted(d.customer_id.unique())})
vm=vehicles.set_index('vehicle_type').vehicle_id; lm=locations.set_index('location_name').location_id
b=d[['booking_id','date','time','booking_status','customer_id']].copy(); b['vehicle_id']=d.vehicle_type.map(vm); b['pickup_id']=d.pickup_location.map(lm); b['drop_id']=d.drop_location.map(lm)
r=d[['booking_id','booking_value','ride_distance','driver_ratings','customer_rating','payment_method']].copy(); r=r[d.booking_value.notna()].copy()
c=d[['booking_id','reason_for_cancelling_by_customer','driver_cancellation_reason','incomplete_rides_reason']].copy(); c=c[c.iloc[:,1:].notna().any(axis=1)].copy()
# Inject non-overlapping or independently recoverable defects; retain structural nulls.
log=[]
def dirty(table,frame,col,count,fn,kind,eligible=None):
    ids=rng.choice(frame.index if eligible is None else eligible,count,replace=False)
    frame.loc[ids,col]=frame.loc[ids,col].map(fn); log.append([table,col,kind,count])
b['date']=b.date.dt.strftime('%Y-%m-%d')
dirty('bookings',b,'date',2250,lambda x:pd.Timestamp(x).strftime('%d/%m/%Y'),'alternate date format')
dirty('bookings',b,'booking_status',4500,lambda x:' '+x.lower()+' ','case and whitespace')
dirty('bookings',b,'customer_id',900,lambda x:' '+x+' ','whitespace')
dirty('ride_details',r,'payment_method',1800,lambda x:' '+x.lower()+' ','case and whitespace',r.index[r.payment_method.notna()])
dirty('ride_details',r,'driver_ratings',600,lambda x:9.9,'out-of-range rating',r.index[r.driver_ratings.notna()])
dirty('ride_details',r,'ride_distance',450,lambda x:-x-1,'negative distance',r.index[r.ride_distance.notna()])
dirty('ride_details',r,'customer_rating',600,lambda x:np.nan,'missing rating',r.index[r.customer_rating.notna()])
dirty('ride_exceptions',c,'reason_for_cancelling_by_customer',300,lambda x:' '+x+' ','whitespace',c.index[c.reason_for_cancelling_by_customer.notna()])
for name,frame in [('bookings',b),('ride_details',r),('ride_exceptions',c),('customers',customers),('vehicles',vehicles),('locations',locations)]:
    if name in ['bookings','ride_details','ride_exceptions']:
        k={'bookings':2250,'ride_details':900,'ride_exceptions':450}[name]; frame=pd.concat([frame,frame.sample(k,random_state=42)],ignore_index=True); log.append([name,'all','exact duplicate rows',k])
    frame.sample(frac=1,random_state=42).to_csv(R/f'{name}.csv',index=False)
pd.DataFrame(log,columns=['table','column','defect','injected_count']).to_csv(ROOT/'memo/messiness_log.csv',index=False)
