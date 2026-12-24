from pathlib import Path
import sqlite3
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
queries=[
('Operations','What are total, completed and lost bookings and completion rate?',"SELECT COUNT(*) total, SUM(booking_status='Completed') completed, SUM(booking_status<>'Completed') lost, ROUND(100.0*SUM(booking_status='Completed')/COUNT(*),2) completion_pct FROM uber_master"),
('Operations','How are bookings distributed by status?',"SELECT booking_status, COUNT(*) bookings, ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM uber_master),2) pct FROM uber_master GROUP BY booking_status ORDER BY bookings DESC"),
('Operations','How do monthly bookings, completed rides and revenue trend?',"SELECT month, COUNT(*) bookings, SUM(booking_status='Completed') completed, SUM(completed_revenue) revenue FROM uber_master GROUP BY month ORDER BY month"),
('Operations','How do quarterly completed bookings and revenue compare?',"SELECT quarter, SUM(booking_status='Completed') completed, SUM(completed_revenue) revenue FROM uber_master GROUP BY quarter ORDER BY quarter"),
('Operations','Which hours have the highest demand and loss rate?',"SELECT hour, COUNT(*) bookings, ROUND(100.0*AVG(booking_status<>'Completed'),2) loss_pct FROM uber_master GROUP BY hour ORDER BY bookings DESC"),
('Operations','Which weekdays have highest demand?',"SELECT strftime('%w',date) weekday_sunday_0, COUNT(*) bookings FROM uber_master GROUP BY 1 ORDER BY bookings DESC"),
('Fleet','What is the vehicle-level booking, revenue and contribution breakdown?',"SELECT v.vehicle_type, COUNT(*) bookings, SUM(b.booking_status='Completed') completed, SUM(CASE WHEN b.booking_status='Completed' THEN r.booking_value ELSE 0 END) revenue, ROUND(100.0*SUM(CASE WHEN b.booking_status='Completed' THEN r.booking_value ELSE 0 END)/(SELECT SUM(completed_revenue) FROM uber_master),2) revenue_share_pct FROM bookings b JOIN vehicles v ON b.vehicle_id=v.vehicle_id LEFT JOIN ride_details r ON b.booking_id=r.booking_id GROUP BY v.vehicle_type ORDER BY revenue DESC"),
('Fleet','Which vehicles have the lowest completion rate?',"SELECT vehicle_type, COUNT(*) bookings, ROUND(100.0*AVG(booking_status='Completed'),2) completion_pct FROM uber_master GROUP BY vehicle_type ORDER BY completion_pct"),
('Fleet','What are completed distance totals and averages by vehicle?',"SELECT vehicle_type, ROUND(SUM(ride_distance),2) total_km, ROUND(AVG(ride_distance),2) avg_km, COUNT(ride_distance) measured_rides FROM uber_master WHERE booking_status='Completed' GROUP BY vehicle_type ORDER BY total_km DESC"),
('Fleet','Which vehicles have the highest no-driver-found rate?',"SELECT vehicle_type, SUM(booking_status='No Driver Found') no_driver, ROUND(100.0*AVG(booking_status='No Driver Found'),2) pct FROM uber_master GROUP BY vehicle_type ORDER BY pct DESC"),
('Finance','What are completed revenue, average fare and recorded incomplete booking value?',"SELECT SUM(completed_revenue) revenue, ROUND(AVG(CASE WHEN booking_status='Completed' THEN booking_value END),2) avg_fare, SUM(CASE WHEN booking_status='Incomplete' THEN booking_value ELSE 0 END) incomplete_value FROM uber_master"),
('Finance','Which payment methods generate completed revenue?',"SELECT payment_method, COUNT(*) completed, SUM(booking_value) revenue FROM uber_master WHERE booking_status='Completed' GROUP BY payment_method ORDER BY revenue DESC"),
('Finance','Which customers generate the most completed revenue?',"SELECT customer_id, COUNT(*) rides, SUM(booking_value) revenue FROM uber_master WHERE booking_status='Completed' GROUP BY customer_id ORDER BY revenue DESC,customer_id LIMIT 20"),
('Finance','What is month-over-month revenue growth?',"WITH monthly AS (SELECT month,SUM(completed_revenue) revenue FROM uber_master GROUP BY month), prev AS (SELECT *, LAG(revenue) OVER(ORDER BY month) previous_revenue FROM monthly) SELECT *,ROUND(100.0*(revenue-previous_revenue)/NULLIF(previous_revenue,0),2) growth_pct FROM prev"),
('Finance','How does annual completed revenue compare?',"SELECT substr(date,1,4) year, SUM(completed_revenue) revenue, SUM(booking_status='Completed') completed FROM uber_master GROUP BY 1 ORDER BY 1"),
('Finance','What is completed booking value per measured kilometer by vehicle?',"SELECT vehicle_type, ROUND(SUM(booking_value)/NULLIF(SUM(ride_distance),0),2) value_per_km FROM uber_master WHERE booking_status='Completed' AND ride_distance>0 GROUP BY vehicle_type"),
('Customer experience','Why do customers cancel?',"SELECT e.reason_for_cancelling_by_customer reason,COUNT(*) cancellations FROM bookings b JOIN ride_exceptions e ON b.booking_id=e.booking_id WHERE b.booking_status='Cancelled by Customer' GROUP BY 1 ORDER BY 2 DESC"),
('Customer experience','Why do drivers cancel?',"SELECT driver_cancellation_reason reason,COUNT(*) cancellations FROM uber_master WHERE booking_status='Cancelled by Driver' GROUP BY 1 ORDER BY 2 DESC"),
('Customer experience','Why are rides incomplete?',"SELECT incomplete_rides_reason reason,COUNT(*) rides FROM uber_master WHERE booking_status='Incomplete' GROUP BY 1 ORDER BY 2 DESC"),
('Customer experience','How do monthly cancellations trend?',"SELECT month, SUM(booking_status='Cancelled by Customer') customer_cancel, SUM(booking_status='Cancelled by Driver') driver_cancel FROM uber_master GROUP BY month ORDER BY month"),
('Customer experience','How do first-time, returning and regular riders compare?',"WITH counts AS (SELECT customer_id, COUNT(*) rides FROM uber_master WHERE booking_status='Completed' GROUP BY customer_id), segments AS (SELECT CASE WHEN rides=1 THEN 'First-time' WHEN rides<=4 THEN 'Returning' ELSE 'Regular' END segment,rides FROM counts) SELECT segment, COUNT(*) customers,SUM(rides) completed FROM segments GROUP BY segment"),
('Customer experience','What are average customer and driver ratings by vehicle?',"SELECT vehicle_type, ROUND(AVG(customer_rating),2) avg_customer_rating, ROUND(AVG(driver_ratings),2) avg_driver_rating, COUNT(customer_rating) customer_rating_count, COUNT(driver_ratings) driver_rating_count FROM uber_master WHERE booking_status='Completed' GROUP BY vehicle_type"),
('Customer experience','How do quarterly cancellations trend?',"SELECT quarter,SUM(booking_status='Cancelled by Customer') customer_cancel,SUM(booking_status='Cancelled by Driver') driver_cancel FROM uber_master GROUP BY quarter ORDER BY quarter"),
('Location strategy','Which pickup locations receive most requests?',"SELECT l.location_name,COUNT(*) bookings FROM bookings b JOIN locations l ON b.pickup_id=l.location_id GROUP BY l.location_name ORDER BY bookings DESC,location_name LIMIT 15"),
('Location strategy','Which drop locations are most popular?',"SELECT drop_location,COUNT(*) bookings FROM uber_master GROUP BY drop_location ORDER BY bookings DESC,drop_location LIMIT 15"),
('Location strategy','Which pickup areas have most no-driver incidents?',"SELECT pickup_location,COUNT(*) bookings,SUM(booking_status='No Driver Found') no_driver,ROUND(100.0*AVG(booking_status='No Driver Found'),2) no_driver_pct FROM uber_master GROUP BY pickup_location ORDER BY no_driver DESC LIMIT 15"),
('Location strategy','Which pickup-drop routes have the most completed rides?',"SELECT pickup_location,drop_location,COUNT(*) completed FROM uber_master WHERE booking_status='Completed' GROUP BY 1,2 ORDER BY completed DESC,1,2 LIMIT 20"),
('Location strategy','How does monthly completed distance change?',"SELECT month,ROUND(SUM(ride_distance),2) total_km,ROUND(AVG(ride_distance),2) avg_km FROM uber_master WHERE booking_status='Completed' GROUP BY month ORDER BY month"),
('Location strategy','Which pickup areas and hours are busiest?',"SELECT pickup_location,hour,COUNT(*) bookings FROM uber_master GROUP BY 1,2 ORDER BY bookings DESC,1,2 LIMIT 20"),
('Customer experience','How do payment methods differ among rides with recorded payment data?',"SELECT payment_method,booking_status,COUNT(*) bookings FROM uber_master WHERE payment_method IS NOT NULL GROUP BY 1,2 ORDER BY 1,2")]
if __name__=='__main__':
    out=ROOT/'sql/results';out.mkdir(exist_ok=True)
    with sqlite3.connect(':memory:') as con:
        for p in (ROOT/'data/cleaned').glob('*.csv'):
            pd.read_csv(p).to_sql(p.stem,con,index=False,if_exists='replace')
        pd.read_csv(ROOT/'data/master/uber_master.csv').to_sql('uber_master',con,index=False,if_exists='replace')
        for i,(team,q,sql) in enumerate(queries,1):
            pd.read_sql_query(sql,con).to_csv(out/f'q{i:02d}.csv',index=False)
    (ROOT/'sql/business_queries.sql').write_text('\n\n'.join(f'-- Q{i:02d} | {team}: {q}\n{sql};' for i,(team,q,sql) in enumerate(queries,1)))
    (ROOT/'memo/business_questions.md').write_text('# Stakeholder business questions\n\n'+'\n'.join(f'{i}. **{team}:** {q} ([result](../sql/results/q{i:02d}.csv))' for i,(team,q,sql) in enumerate(queries,1))+'\n\nPayment method is unavailable for cancelled rides; Q30 intentionally does not claim cancellation rates by payment. Currency assumed INR, distance assumed km.\n')
    print(f'Executed {len(queries)} queries successfully')
