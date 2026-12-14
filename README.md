# TransitKPIFramework

A reproducible pipeline for measuring SEPTA bus on-time performance from public real-time data, and a study of how much the reported number depends on the methodological choices behind it.

The analysis crosses six reasonable choices into 1,080 specifications and reports results over the 864 that meet a 5,000-event reliability tier. Across those 864 specifications on the same data, OTP ranged from 20% to 99%. The largest single source of variation was an upstream pipeline choice that almost no published GTFS-RT analysis discloses.

![Specification curve](docs/specification_curve.png)

## Repo

- `septa-archive/`: Dockerized archiver, deployed to a DigitalOcean droplet
- `notebooks/01_explore_gtfs_static.ipynb`: inspect the GTFS static feed
- `notebooks/02_parse_gtfsrt.ipynb`: parse the protobuf archive into DuckDB
- `notebooks/03_trip_matching.ipynb`: match real-time predictions to scheduled stop events
- `notebooks/04_otp_analysis.ipynb`: specification curve and sensitivity analysis
- `notebooks/05_headway_analysis.py`: headway regularity under each snapshot rule
- `docs/`: paper draft and presentation

## Stack

Python, DuckDB, Docker, LaTeX.

## Reproduce

The DuckDB database and raw feed archive are not in the repo (they are large and gitignored). To rebuild from scratch:

1. `pip install -r requirements.txt`
2. Archive the GTFS-RT feed with `septa-archive/` (set `GTFS_RT_URL`, `FETCH_INTERVAL_SECONDS`, `DATA_DIR`; see `septa-archive/docker-compose.yml`). This builds the raw snapshot archive over time.
3. Download the matching SEPTA GTFS static feed into `data/google_bus/`.
4. Run the notebooks in order: `02` (parse to DuckDB) → `03` (trip matching) → `04` (specification curve + sensitivity). `05_headway_analysis.py` can run after `04`.

Paths are resolved from the repo root. Set the `TRANSIT_KPI_ROOT` environment variable to point at a checkout elsewhere; otherwise the notebooks infer the root from where Jupyter is launched (repo root or `notebooks/`).

## Power BI Dashboard

An interactive dashboard for exploring OTP across the 864 primary-tier specifications. Filter by snapshot rule, lateness window, and other choices to see how the reported number changes.
![Power BI dashboard](docs/dashboard.png)

## Contact

Tobi Bussiek · M.S. Computer Science, West Chester University of Pennsylvania (May 2026)
