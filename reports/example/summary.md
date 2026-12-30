# Voykii · Synthetic example

Eight invented records for testing only.

**8 bookings** · 3 cancellation flags (37.50%)

City Hotel had a higher flagged share than Resort Hotel by 25.00 percentage points.

| Hotel | Bookings | Flagged % | Canceled | No-show | Stays valued | Estimated value |
|---|---:|---:|---:|---:|---:|---:|
| City Hotel | 4 | 50.00% | 2 | 0 | 1 | 361.50 |
| Resort Hotel | 4 | 25.00% | 0 | 1 | 2 | 580.00 |

The source flag can include no-shows. The outcome columns use final reservation status. Value sums the daily rate times nights for checked-out stays with positive nights and a nonnegative rate. It estimates stay value in source currency. Payments are unavailable.

## Quality review

Flags can overlap. The pipeline preserves all records, including every member of a repeated group.

| Check | Rows | Share |
|---|---:|---:|
| Country unknown | 1 | 12.500% |
| Children missing | 1 | 12.500% |
| Agent missing | 4 | 50.000% |
| Zero guests | 1 | 12.500% |
| Zero nights | 1 | 12.500% |
| Negative adr | 1 | 12.500% |
| Repeat candidates | 2 | 25.000% |
| Status mismatch | 0 | 0.000% |

## Run evidence

PostgreSQL totals matched the input by hotel for rows, flags and nights.

- Elapsed time through reconciliation and SQL queries was 0.112 seconds.
- Generated at 2026-12-30T10:32:17+00:00
- Source SHA-256 `82d678f5ed0f979818af575aa0712702cbcbb35b45075a82d75ecc16b93d961e`

[hotel summary](hotel_summary.csv) · [monthly](monthly.csv) · [channel mix](channel_mix.csv) · [country mix](country_mix.csv) · [quality](quality.csv)
