from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass(slots=True)
class Stop:
    stop_id: str
    name: str
    latitude: float
    longitude: float
    parent_station: str | None = None


@dataclass(slots=True)
class Route:
    route_id: str
    short_name: str
    long_name: str
    route_type: int


@dataclass(slots=True)
class Trip:
    trip_id: str
    route_id: str
    service_id: str
    headsign: str = ""
    shape_id: str | None = None


@dataclass(slots=True)
class StopTime:
    trip_id: str
    stop_id: str
    arrival_time: str
    departure_time: str
    stop_sequence: int


@dataclass(slots=True)
class Transfer:
    from_stop_id: str
    to_stop_id: str
    min_transfer_time: int | None = None


@dataclass(slots=True)
class ServiceWindow:
    service_id: str
    start_date: str
    end_date: str
    monday: bool
    tuesday: bool
    wednesday: bool
    thursday: bool
    friday: bool
    saturday: bool
    sunday: bool


@dataclass(slots=True)
class GtfsDataset:
    stops: list[Stop] = field(default_factory=list)
    routes: list[Route] = field(default_factory=list)
    trips: list[Trip] = field(default_factory=list)
    stop_times: list[StopTime] = field(default_factory=list)
    transfers: list[Transfer] = field(default_factory=list)
    service_windows: list[ServiceWindow] = field(default_factory=list)


@dataclass(slots=True)
class Departure:
    stop_id: str
    trip_id: str
    route_id: str
    departure_time: str


@dataclass(slots=True)
class Leg:
    trip_id: str
    route_id: str
    origin_stop_id: str
    destination_stop_id: str
    departure_time: str
    arrival_time: str


@dataclass(slots=True)
class Itinerary:
    origin_stop_id: str
    destination_stop_id: str
    travel_date: date
    legs: list[Leg]
    total_transfers: int
