# How Voykii treats each booking

## One row per source record

The CSV has no stable reservation ID. Two unrelated bookings can share all visible fields after anonymization. The loader assigns a row number within each file, records its file digest in the load log and flags every member of a repeated group before transforming the fields. It keeps each row. The row number cannot link bookings across exports.

The eight-row example includes identical records 2 and 7. Both are City Hotel cancellations. Dropping one would change that hotel's flagged share from 2/4 (50%) to 1/3 (33.33%). The review flag makes this ambiguity visible.

## Warehouse model

```mermaid
erDiagram
    DIM_HOTEL ||--o{ FACT_BOOKINGS : hotel_id
    DIM_COUNTRY ||--o{ FACT_BOOKINGS : country_id
    DIM_CHANNEL ||--o{ FACT_BOOKINGS : channel_id
    DIM_DATE ||--o{ FACT_BOOKINGS : arrival
    FACT_BOOKINGS {
        int source_row PK
        int hotel_id FK
        int country_id FK
        int channel_id FK
        date arrival FK
        int total_nights
        int total_guests
        numeric adr
        boolean is_canceled
        text status
    }
```

Dimension keys other than the date are assigned on refresh and belong to that snapshot. The SQL view `booking_detail` joins the four dimensions before the aggregate queries run.

## Rules and tradeoffs

| Condition | Action | Reason |
|---|---|---|
| Missing country or distribution channel | Label as Unknown | Keep totals complete. |
| Missing child count | Keep total guests null and set a flag | Zero would invent information. |
| Missing agent | Flag it | Direct bookings may have no intermediary. |
| Negative daily rate or zero nights | Count the row and exclude it from the value estimate | The source does not explain these amounts. |
| Known zero guests | Flag for review | The reported guest count warrants inspection. |
| Invalid date, status, flag, required number or negative headcount | Stop the batch | A partial refresh would change the denominator. |
| Cancellation flag differs from the combined canceled and no-show statuses | Count the mismatch | Preserve both source fields for review. |

The flag rate is the sum of `is_canceled` divided by all rows in the group. Use the separate outcome fields to distinguish a cancellation from a no-show. The estimated stay value sums ADR times total nights for eligible checked-out stays. The full stay belongs to the month of arrival. Room inventory, refunds and payments are unknown.

## Recovery

The loader uses a temporary staging table, a transaction-scoped advisory lock and transactional replacement of the warehouse. It verifies bookings, flags and nights per hotel before committing. A database error rolls back the refresh and its audit entry. A failed report export can occur after commit. Close any CSV open in Excel, rerun the command and check the digest and timestamp in the summary.

The cache uses a mutable upstream URL. A stored SHA-256 identifies the bytes processed. It does not authenticate a release. To review a changed source, move the cached file to a backup outside the repository before downloading again. Changing the expected schema or counts requires a reviewed code change.
