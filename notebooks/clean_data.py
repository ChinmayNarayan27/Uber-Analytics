from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
raw=ROOT/'data/raw'; clean=ROOT/'data/cleaned'; audit=[]; tables={}
for p in sorted(raw.glob('*.csv')):
    df=pd.read_csv(p); before=len(df); df=df.drop_duplicates().copy()
    audit.append([p.stem,'exact duplicates removed',before-len(df)])
    for col in df.select_dtypes(include='object'):
        df[col]=df[col].str.strip()
    if p.stem=='bookings':
        df['date']=pd.to_datetime(df.date,format='%Y-%m-%d',errors='coerce').fillna(pd.to_datetime(df.date,format='%d/%m/%Y',errors='coerce'))
        df['booking_status']=df.booking_status.str.title().replace({'Cancelled By Customer':'Cancelled by Customer','Cancelled By Driver':'Cancelled by Driver'})
    if p.stem=='ride_details':
        df['payment_method']=df.payment_method.str.title().replace({'Upi':'UPI'})
        for col in ['driver_ratings','customer_rating','ride_distance']:
            bad=df[col].notna() & (~df[col].between(1,5) if 'rating' in col else (df[col]<0)); audit.append([p.stem,col+' invalid values set to null',int(bad.sum())]); df.loc[bad,col]=float('nan')
    key={'bookings':'booking_id','ride_details':'booking_id','ride_exceptions':'booking_id','customers':'customer_id','vehicles':'vehicle_id','locations':'location_id'}[p.stem]
    assert df[key].notna().all() and df[key].is_unique,p.stem
    tables[p.stem]=df; df.to_csv(clean/p.name,index=False)
b=tables['bookings']; assert len(b)==450000 and b.date.notna().all(); assert b.date.min()==pd.Timestamp('2024-01-01') and b.date.max()==pd.Timestamp('2025-12-31')
for child,parent,col in [('bookings','customers','customer_id'),('bookings','vehicles','vehicle_id'),('ride_details','bookings','booking_id'),('ride_exceptions','bookings','booking_id')]: assert tables[child][col].isin(tables[parent][col]).all()
for col in ['pickup_id','drop_id']: assert b[col].isin(tables['locations'].location_id).all()
m=b.merge(tables['vehicles'],on='vehicle_id',validate='many_to_one')
for col in ['pickup','drop']:
    m=m.merge(tables['locations'].rename(columns={'location_id':col+'_id','location_name':col+'_location'}),on=col+'_id',validate='many_to_one')
for t in ['ride_details','ride_exceptions']: m=m.merge(tables[t],on='booking_id',how='left',validate='one_to_one')
for status,col in [('Cancelled by Customer','cancelled_rides_by_customer'),('Cancelled by Driver','cancelled_rides_by_driver'),('Incomplete','incomplete_rides')]:
    if status=='Incomplete': m[col]=m.incomplete_rides_reason.notna().astype(int)
    else: m[col]=m.booking_status.eq(status).astype(int)
m['hour']=pd.to_datetime(m.time,format='%H:%M:%S').dt.hour
m['month']=m.date.dt.strftime('%Y-%m'); m['quarter']=m.date.dt.to_period('Q').astype(str)
m['completed_revenue']=m.booking_value.where(m.booking_status.eq('Completed'),0)
assert len(m)==len(b) and m.booking_id.is_unique
m.sort_values(['date','time','booking_id']).to_csv(ROOT/'data/master/uber_master.csv',index=False)
pd.DataFrame(audit,columns=['table','action','count']).to_csv(ROOT/'memo/cleaning_audit.csv',index=False)
print(m.booking_status.value_counts()); print(m.groupby('booking_status').booking_value.agg(['count','sum'])); print(m.groupby('vehicle_type').completed_revenue.sum().sort_values(ascending=False)); print(m.groupby('month').size().head()); print({k:len(v) for k,v in tables.items()}); print(m.payment_method.value_counts()); print(m[m.booking_status.eq('Completed')].ride_distance.sum()); print(m[m.booking_status.eq('Completed')].driver_ratings.mean())
