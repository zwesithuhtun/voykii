# Verification record

## What was exercised

The reference run used Python 3.12, pandas 2.2.3, psycopg 3.3.11 and PostgreSQL 16.2. The standard-library unittest runner passed 14 cases using the same tests collected by pytest. Nine exercised parsing and transformations and five used separate PostgreSQL test schemas.

| Test | Observed outcome |
|---|---|
| Eight-row example | Eight facts, three cancellation flags, two cancellations, one no-show |
| Unknown child count | Guest total remained null |
| Duplicate group | Both records preserved and flagged |
| Repeated load | All five aggregate tables matched |
| Shorter replacement | Three current facts after replacing eight with three |
| Negative nights injected after cleaning | Database check failed and restored the previous eight facts and single log entry |

The [sample output](../reports/example/summary.md) contains invented records. Only a successful public-data run produces the historical report in `reports/latest`.

## Synthetic scale check

`python -m tests.benchmark` generates 119,390 rows and 32 columns from the small fixture. It uses a disposable schema and never writes to the public report folder. Measured times on the reference environment were 7.612 s and 6.466 s. All five SQL results matched on the second pass.

The timer covers in-memory CSV parsing, transformation, PostgreSQL loading, reconciliation, SQL results and commit. It excludes data generation, network transfer, container startup and report export. These two measurements describe one environment and one synthetic distribution. They are unsuitable for predicting production performance.

## Reproduce

Run the commands in the [README](../README.md) with Docker Compose. For a native Python environment, install the pinned requirements and point `DATABASE_URL` at a dedicated PostgreSQL database that permits schema creation. Run `python -m pytest -q`. Without a connection, the database cases are skipped.

The reference verification used native PostgreSQL and Python. Docker, hosted Actions and the original CSV require separate runs. A full run should show both expected hotel counts and a successful reconciliation. Compare the two hotel rows and check the no-show counts before interpreting the flag rate.
