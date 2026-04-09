from __future__ import annotations

import statistics
import time
from dataclasses import dataclass
from datetime import date

from redix.backends.base import TripPlanningBackend
from redix.benchmarks.scenarios import BenchmarkScenario
from redix.config import BenchmarkConfig


@dataclass(slots=True)
class BenchmarkMeasurement:
    backend_name: str
    scenario_name: str
    iteration_count: int
    average_ms: float
    median_ms: float
    min_ms: float
    max_ms: float


class BenchmarkRunner:
    def __init__(self, backend: TripPlanningBackend, config: BenchmarkConfig) -> None:
        self.backend = backend
        self.config = config

    def run_query_scenario(self, scenario: BenchmarkScenario) -> BenchmarkMeasurement:
        durations = []
        sample_date = date.fromisoformat(self.config.benchmark_date)
        target_stop_id = self.config.sample_stop_ids[0] if self.config.sample_stop_ids else "sample-stop"

        for _ in range(self.config.measured_iterations):
            started = time.perf_counter()
            if scenario.name == "nearest_stops":
                self.backend.nearest_stops(
                    self.config.origin_coordinates[0],
                    self.config.origin_coordinates[1],
                    self.config.query_radius_meters,
                )
            elif scenario.name == "stop_departures":
                self.backend.departures_for_stop(
                    target_stop_id,
                    sample_date,
                    "07:00:00",
                    "08:00:00",
                )
            elif scenario.name == "trip_stop_sequence":
                self.backend.trip_stop_sequence("sample-trip")
            elif scenario.name == "direct_trip_search":
                self.backend.direct_itineraries(
                    "origin-stop",
                    "destination-stop",
                    sample_date,
                    "07:00:00",
                )
            elif scenario.name == "one_transfer_search":
                self.backend.one_transfer_itineraries(
                    "origin-stop",
                    "destination-stop",
                    sample_date,
                    "07:00:00",
                )
            ended = time.perf_counter()
            durations.append((ended - started) * 1000)

        return BenchmarkMeasurement(
            backend_name=self.backend.name,
            scenario_name=scenario.name,
            iteration_count=len(durations),
            average_ms=statistics.fmean(durations) if durations else 0.0,
            median_ms=statistics.median(durations) if durations else 0.0,
            min_ms=min(durations) if durations else 0.0,
            max_ms=max(durations) if durations else 0.0,
        )
