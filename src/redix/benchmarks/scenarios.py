from __future__ import annotations

from dataclasses import dataclass

from redix.config import BenchmarkConfig


@dataclass(slots=True)
class BenchmarkScenario:
    name: str
    description: str
    metric_focus: tuple[str, ...]


def default_scenarios(config: BenchmarkConfig) -> list[BenchmarkScenario]:
    _ = config
    return [
        BenchmarkScenario(
            name="nearest_stops",
            description="Find nearby stops for an origin coordinate.",
            metric_focus=("p50 latency", "p95 latency", "throughput"),
        ),
        BenchmarkScenario(
            name="stop_departures",
            description="Fetch departures for a stop inside a one-hour window.",
            metric_focus=("p50 latency", "p95 latency", "result cardinality"),
        ),
        BenchmarkScenario(
            name="trip_stop_sequence",
            description="Reconstruct the ordered stops for a trip.",
            metric_focus=("p50 latency", "p99 latency"),
        ),
        BenchmarkScenario(
            name="direct_trip_search",
            description="Search direct itineraries between candidate origin and destination stops.",
            metric_focus=("p50 latency", "p95 latency", "accuracy parity"),
        ),
        BenchmarkScenario(
            name="one_transfer_search",
            description="Search one-transfer itineraries using transfer adjacency data.",
            metric_focus=("p95 latency", "p99 latency", "accuracy parity"),
        ),
        BenchmarkScenario(
            name="ingestion",
            description="Load GTFS entities and build indexes for both databases.",
            metric_focus=("load duration", "index build duration", "memory footprint"),
        ),
    ]
