# Redix

Redix is a benchmark scaffold for comparing Redis and MongoDB when serving
trip-planning workloads over static GTFS feeds.

## Goals

- Load a large GTFS feed into Redis and MongoDB using the same logical model.
- Run the same trip-planning scenarios against both backends.
- Record ingestion, storage, and query-performance metrics.
- Produce a written checkpoint report tied to the benchmark design.

## Project layout

- `src/redix/data` shared GTFS parsing and validation
- `src/redix/backends` backend abstraction plus Redis and MongoDB adapters
- `src/redix/app` trip-planning service logic
- `src/redix/benchmarks` benchmark scenarios and runners
- `report` checkpoint write-up

## Quick start

1. Create a Python 3.11+ environment.
2. Install the package in editable mode with `pip install -e .`.
3. Start Redis and MongoDB with `docker compose up -d`.
4. Run `python -m redix.cli benchmark-plan` to inspect the configured scenarios.

## Current status

This repository currently contains the first implementation pass:

- shared GTFS domain models
- CSV-based GTFS loader
- backend interface and backend skeletons
- benchmark scenario definitions and a simple runner
- a minimal trip-planning service flow
- a draft report outline and narrative

The database-specific write paths and optimized query implementations are still
intended to be extended in later iterations.
