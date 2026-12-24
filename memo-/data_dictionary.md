# Data dictionary and relationships

`bookings` is the central fact (one request). `customers`, `vehicles`, and `locations` are lookups. `ride_details` and `ride_exceptions` are optional one-to-one booking extensions.

| Table | Columns and meaning |
|---|---|
| bookings | booking_id (PK, text); date (ISO date after cleaning); time (HH:MM:SS); booking_status (Completed, Cancelled by Customer, Cancelled by Driver, No Driver Found, Incomplete); customer_id (FK); vehicle_id (FK); pickup_id and drop_id (both locations FKs) |
| customers | customer_id (PK, anonymized source identifier; no personal details) |
| vehicles | vehicle_id (PK); vehicle_type (source category) |
| locations | location_id (PK); location_name (source location name) |
| ride_details | booking_id (PK and FK); booking_value (numeric, assumed INR); ride_distance (numeric, assumed km); driver_ratings and customer_rating (1–5, nullable); payment_method (text, nullable) |
| ride_exceptions | booking_id (PK and FK); reason_for_cancelling_by_customer; driver_cancellation_reason; incomplete_rides_reason (only applicable reason populated) |
| uber_master | All booking fields, vehicle_type, pickup_location, drop_location, ride detail and exception fields; cancelled_rides_by_customer, cancelled_rides_by_driver, incomplete_rides (0/1 flags); hour (0–23); month (YYYY-MM); quarter (YYYYQn); completed_revenue (booking value only for completed rides, otherwise 0) |

Relationships: customers 1:N bookings; vehicles 1:N bookings; locations 1:N bookings (pickup and drop roles); bookings 1:0..1 ride_details and ride_exceptions. No-driver-found requests lack exception reasons in the original source. Structural blanks are valid and must not be converted to zero values. Missing ratings are excluded from average rating calculations. The source does not define who submitted each rating; retain source column labels.

## Cleaning decisions
See `messiness_log.csv` for each injected defect and `cleaning_audit.csv` for duplicate and invalid-value removal counts. The generator injects 600 extra missing customer ratings, which are intentionally left null. The mixed date formats are parsed separately so ambiguous dates are not swapped. Raw duplicate rows are copies of already-dirtied records, so counts of injected cell defects refer to unique bookings before duplication. No rows are discarded except exact duplicates. IDs, business outcome and monetary values are not deliberately corrupted.
