# Redis and MongoDB Benchmarking for GTFS Trip Planning

## Introduction to GTFS Data

General Transit Feed Specification, or GTFS, is a standard format for publishing
public transportation schedules and related geographic information. A static GTFS
feed is typically a zip archive of CSV files that describe transit agencies,
stops, routes, trips, stop times, service calendars, and transfer rules.

GTFS is useful for trip planning because it combines spatial data with schedule
data. A planner can use stop coordinates to find nearby boarding points, then use
trip and stop-time tables to compute direct trips or transfer-based itineraries
for a given date and departure time.

## Overview of Redis and MongoDB

Redis is an in-memory data structure store that is commonly used as a cache,
message broker, and low-latency operational database. MongoDB is a document
database that stores JSON-like BSON documents with flexible schemas and rich query
capabilities.

Both systems differ from traditional SQL databases because they do not center the
data model around normalized tables joined by relational queries. Redis favors
explicit key design and specialized data structures such as hashes, sorted sets,
and geospatial indexes. MongoDB favors document-oriented modeling, secondary
indexes, aggregation pipelines, and geospatial queries over semi-structured data.

Key Redis features relevant to GTFS include low-latency lookups, sorted sets for
time-ordered data, and geospatial indexing for nearby stop search. Key MongoDB
features include flexible document modeling, compound indexes, geospatial support,
and expressive filtering for trip and stop-time queries.

## Benchmarking Criteria

An application-based benchmark should measure the behavior that matters to trip
planning rather than synthetic database operations. The most important criteria
are ingestion time, index-build cost, storage footprint, memory footprint, query
latency, throughput, result correctness, and scaling behavior as the GTFS dataset
grows.

Benchmarking application scenarios matters because different databases excel at
different workloads. Redis may look stronger in pure lookup latency, while
MongoDB may be easier to model and query when the workload needs flexible
document retrieval. A trip planner cares about user-facing operations such as
finding nearby stops and computing itineraries, so those operations should define
the benchmark.

## Data Ingestion and Storage

The benchmark scaffold ingests the GTFS files `stops.txt`, `routes.txt`,
`trips.txt`, `stop_times.txt`, `calendar.txt`, and `transfers.txt` through a
shared CSV loader. That loader converts source rows into a common in-memory model
before either backend-specific ingestion path runs.

In Redis, the current scaffold stores stop records in hashes, stop locations in a
geospatial index, and transfers in adjacency lists. The intended full design also
includes sorted sets for stop departures and ordered trip stop sequences. In
MongoDB, the scaffold stores stops as documents with GeoJSON coordinates,
stop-times as indexed documents, and transfers as separate documents keyed by
origin stop.

Redis storage is more explicit and operational: the developer decides how each
access pattern maps to keys and data structures. MongoDB storage is more natural
for GTFS-shaped records because collections and compound indexes can represent the
source feed with less custom serialization logic.

## Query Performance

Trip-planning queries typically include:

1. Find nearby stops from a latitude and longitude.
2. Find departures from a stop in a time window on a service date.
3. Reconstruct the ordered stop sequence for a trip.
4. Find direct trips between origin and destination stops.
5. Find one-transfer itineraries using transfer rules.

Redis handles the first two classes of queries well when the keys are designed to
match the exact access path. Geospatial stop lookups and time-ordered departures
map naturally to Redis indexes. MongoDB handles these queries through geospatial
indexes and compound secondary indexes, which are usually easier to define and
maintain but may introduce higher latency than an optimized in-memory Redis path.

The current scaffold exposes benchmark scenarios for nearby-stop search,
stop-departure lookup, trip stop reconstruction, direct-trip search, one-transfer
search, and full ingestion timing. Those scenarios are designed so the same
logical query can be run against both backends.

## Scalability and Efficiency

Redis scales well for read-heavy, low-latency workloads when the working set fits
comfortably in memory. That is attractive for large trip-planning systems that
need fast geospatial and traversal-oriented lookups, but it can become expensive
as GTFS data volume and derived indexes grow.

MongoDB generally offers a more storage-efficient persistence story and a more
straightforward path for managing large document collections, especially when the
data model stays close to the source GTFS feed. For very large datasets, MongoDB
may be easier to scale operationally, while Redis may still outperform it for the
most latency-sensitive paths if the memory budget is available.

For a large-scale trip-planning application, Redis is the stronger candidate when
the core requirement is very fast lookup and itinerary expansion on a mostly
read-heavy workload. MongoDB is the stronger candidate when schema flexibility,
developer ergonomics, and durable document storage are the primary concerns.

## Practical Application Design

The scaffold includes a simple trip-planning service layer. It accepts origin and
destination coordinates, a travel date, and a departure time. It then resolves
candidate nearby stops for origin and destination, checks direct itineraries
first, and finally checks one-transfer itineraries while also exposing transfer
options from candidate origin stops.

To implement the full application, the next steps are:

1. Complete backend ingestion for departures, trip stop sequences, and service-day filtering.
2. Add direct-trip and one-transfer search logic to both backends.
3. Add parity tests to confirm both backends return equivalent trip results.
4. Run the benchmark harness across a production-like GTFS feed.
5. Record measured ingestion, latency, and throughput results in this report.

## Conclusion

Redis offers stronger raw latency potential, efficient geospatial access, and a
good fit for traversal-heavy trip-planning queries when the schema is engineered
carefully. Its disadvantages are higher modeling effort, likely higher memory
cost, and more manual management of derived indexes.

MongoDB offers simpler persistence, more natural document storage for GTFS data,
and richer query flexibility with compound and geospatial indexes. Its tradeoff
is that some itinerary-oriented queries may require more index tuning or more
work per query than an optimized Redis layout.

Based on the benchmark design and expected workload, Redis is the preferred
choice for future projects where trip-planning latency is the primary objective
and the team is willing to invest in a specialized operational model. MongoDB is
the better fit when the project values simpler data modeling and more general
document-query flexibility. The final project recommendation should be confirmed
with measured benchmark results before it is treated as definitive.
