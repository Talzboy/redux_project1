from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class BackendConfig:
    redis_url: str = "redis://localhost:6379/0"
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_database: str = "redix"


@dataclass(slots=True)
class BenchmarkConfig:
    dataset_root: Path = Path("data/gtfs")
    warmup_iterations: int = 25
    measured_iterations: int = 100
    concurrency_levels: tuple[int, ...] = (1, 10, 50)
    query_radius_meters: int = 750
    time_window_minutes: int = 60
    benchmark_date: str = "2026-04-09"
    origin_coordinates: tuple[float, float] = (40.7128, -74.0060)
    destination_coordinates: tuple[float, float] = (40.7580, -73.9855)
    sample_stop_ids: list[str] = field(default_factory=list)
