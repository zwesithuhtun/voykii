# Voykii

**Hotel booking data pipeline** · Python 3.12 · pandas · PostgreSQL 16 · Docker Compose · GitHub Actions

**[View the full report for 119,390 hotel bookings](reports/latest/summary.md)**

How much does the cancellation rate change when a hotel counts no-shows separately? Across both hotels, 43,017 bookings ended in cancellation (36.03%). Including 1,207 no-shows raised the rate to 37.04%, a difference of **1.01 percentage points**.

Voykii compares the source cancellation flag with each reservation’s final status, identifies missing guest counts and checks that reloading the same file preserves totals.

[Business queries](sql/business_analysis.sql) · [SQL views](sql/analytics.sql) · [Quality rules](docs/decisions.md) · [Test evidence](docs/verification.md) · [Synthetic example](reports/example/summary.md)

## Run the pipeline

Start Docker Desktop with Linux containers or use Docker Engine with Compose v2. In the directory containing `compose.yaml`, run the following command.

```sh
docker compose run --rm --build pipeline
```

The container runs the test suite, reads a local `data/raw/hotels.csv` if present, or downloads the [TidyTuesday snapshot](https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-02-11). It transforms and loads the data, checks SQL totals against pandas, then writes **`reports/latest/summary.md`** and five CSVs. The raw file stays outside Git. No host Python setup or database installation is needed.

The full input must have 119,390 records and 32 fields. Expected counts from the source study are 79,330 City Hotel and 40,060 Resort Hotel bookings. These are input checks. Run evidence comes from the generated report.

To try eight invented records without downloading hotel data, use the separate example schema and output directory.

```sh
docker compose run --rm --build pipeline python -m src.pipeline --sample
```

## How the data moves

```mermaid
flowchart TD
    A[Hotel CSV] --> B[Validate fields and derive totals]
    B --> C[PostgreSQL staging via COPY]
    C --> D[Refresh facts and dimensions]
    D --> E{Do totals agree?}
    E -->|Yes| F[Commit and export reports]
    E -->|No| G[Roll back to the last snapshot]
```

Each fact represents **one source row**. Four dimensions describe hotel, country, channel and arrival date. The database holds the latest snapshot, plus a log of successful runs. Repeating a file preserves the facts and aggregate results while adding a log entry.

| Output | Question |
|---|---|
| `hotel_summary.csv` | How do cancellation flags, cancellations and no-shows compare? |
| `monthly.csv` | Which arrival months had the most check-outs? |
| `channel_mix.csv` | How does lead time vary by distribution channel? |
| `country_mix.csv` | Where do bookings originate, including unknown countries? |
| `quality.csv` | Which fields or records need review? |

## Explore the warehouse

Run this after a full load. The [inspection queries](sql/inspect.sql) include a comparison by lead time.

```sh
docker compose exec db psql -U voykii -d voykii -c "SELECT * FROM voykii.hotel_summary ORDER BY hotel"
```

In PowerShell, run all the inspection queries with one command.

```powershell
Get-Content .\sql\inspect.sql | docker compose exec -T db psql -U voykii -d voykii -v ON_ERROR_STOP=1
```

Run the checks independently, benchmark the **synthetic** workload, or stop the services while retaining the local database.

```sh
docker compose run --rm --build pipeline python -m pytest -q
docker compose run --rm pipeline python -m tests.benchmark
docker compose down
```

## Reproducibility

[GitHub Actions](.github/workflows/checks.yml) runs tests and the synthetic sample on pushes and pull requests. A push to `main` or a manual run also processes the public CSV. Reports are attached to the workflow run. The workflow has read-only repository permissions and does not change tracked files.

The loader uses an isolated Compose network and a named PostgreSQL volume. The example credentials in Compose are for local development only. No database port is published. Use one local run at a time to keep the report files consistent.

## Source and scope

Nuno António, Ana de Almeida and Luís Nunes, [Hotel booking demand datasets](https://doi.org/10.1016/j.dib.2018.11.126), Data in Brief, 2019. The [TidyTuesday CSV and dictionary](https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-02-11) combine two anonymized Portuguese hotels with arrivals from July 2015 through August 2017.

The observations describe historical bookings. The study omits direct customer identifiers. The estimated value metric uses average daily rate and stay length. The source contains no payment ledger. Differences between two hotels cannot establish a causal effect or a market-wide pattern.
