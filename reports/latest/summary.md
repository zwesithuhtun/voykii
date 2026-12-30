# Voykii · Hotel booking demand

[TidyTuesday, February 2020](https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-02-11)

**119,390 bookings** · 44,224 cancellation flags (37.04%)

City Hotel had a higher flagged share than Resort Hotel by 13.97 percentage points.

| Hotel | Bookings | Flagged % | Canceled | No-show | Stays valued | Estimated value |
|---|---:|---:|---:|---:|---:|---:|
| City Hotel | 79,330 | 41.73% | 32,186 | 916 | 45,920 | 14,394,410.18 |
| Resort Hotel | 40,060 | 27.76% | 10,831 | 291 | 28,565 | 11,601,914.03 |

The source flag can include no-shows. The outcome columns use final reservation status. Value sums the daily rate times nights for checked-out stays with positive nights and a nonnegative rate. It estimates stay value in source currency. Payments are unavailable.

## Quality review

Flags can overlap. The pipeline preserves all records, including every member of a repeated group.

| Check | Rows | Share |
|---|---:|---:|
| Country unknown | 488 | 0.409% |
| Children missing | 4 | 0.003% |
| Agent missing | 16,340 | 13.686% |
| Zero guests | 180 | 0.151% |
| Zero nights | 715 | 0.599% |
| Negative adr | 1 | 0.001% |
| Repeat candidates | 40,165 | 33.642% |
| Status mismatch | 0 | 0.000% |

## Run evidence

PostgreSQL totals matched the input by hotel for rows, flags and nights.

- Elapsed time through reconciliation and SQL queries was 11.258 seconds.
- Generated at 2026-12-30T10:43:00+00:00
- Source SHA-256 `7c2ae42a7353905ea136e5c2287f17c92c5435826598bfbb8491c6f0c7b1fc06`

[hotel summary](hotel_summary.csv) · [monthly](monthly.csv) · [channel mix](channel_mix.csv) · [country mix](country_mix.csv) · [quality](quality.csv)
