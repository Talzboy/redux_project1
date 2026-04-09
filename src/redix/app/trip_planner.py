from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from redix.backends.base import TripPlanningBackend
from redix.models import Itinerary, Stop, Transfer


@dataclass(slots=True)
class TripPlanRequest:
    origin_latitude: float
    origin_longitude: float
    destination_latitude: float
    destination_longitude: float
    travel_date: date
    departure_time: str
    radius_meters: int = 750


@dataclass(slots=True)
class TripPlanResult:
    origin_candidates: list[Stop]
    destination_candidates: list[Stop]
    direct_itineraries: list[Itinerary]
    one_transfer_itineraries: list[Itinerary]
    transfer_options: dict[str, list[Transfer]]


class TripPlanner:
    def __init__(self, backend: TripPlanningBackend) -> None:
        self.backend = backend

    def plan(self, request: TripPlanRequest) -> TripPlanResult:
        origin_candidates = self.backend.nearest_stops(
            request.origin_latitude,
            request.origin_longitude,
            request.radius_meters,
        )
        destination_candidates = self.backend.nearest_stops(
            request.destination_latitude,
            request.destination_longitude,
            request.radius_meters,
        )

        direct_itineraries: list[Itinerary] = []
        one_transfer_itineraries: list[Itinerary] = []
        transfer_options: dict[str, list[Transfer]] = {}

        for origin_stop in origin_candidates[:3]:
            transfer_options[origin_stop.stop_id] = self.backend.transfer_options(origin_stop.stop_id)
            for destination_stop in destination_candidates[:3]:
                direct_itineraries.extend(
                    self.backend.direct_itineraries(
                        origin_stop.stop_id,
                        destination_stop.stop_id,
                        request.travel_date,
                        request.departure_time,
                    )
                )
                one_transfer_itineraries.extend(
                    self.backend.one_transfer_itineraries(
                        origin_stop.stop_id,
                        destination_stop.stop_id,
                        request.travel_date,
                        request.departure_time,
                    )
                )

        return TripPlanResult(
            origin_candidates=origin_candidates,
            destination_candidates=destination_candidates,
            direct_itineraries=direct_itineraries,
            one_transfer_itineraries=one_transfer_itineraries,
            transfer_options=transfer_options,
        )
