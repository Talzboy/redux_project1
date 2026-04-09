from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from redix.models import Departure, GtfsDataset, Itinerary, Stop, StopTime, Transfer


class TripPlanningBackend(ABC):
    """Common interface used by the application and benchmark layers."""

    name: str

    @abstractmethod
    def connect(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def disconnect(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def ingest(self, dataset: GtfsDataset) -> None:
        raise NotImplementedError

    @abstractmethod
    def nearest_stops(self, latitude: float, longitude: float, radius_meters: int) -> list[Stop]:
        raise NotImplementedError

    @abstractmethod
    def departures_for_stop(
        self,
        stop_id: str,
        travel_date: date,
        start_time: str,
        end_time: str,
    ) -> list[Departure]:
        raise NotImplementedError

    @abstractmethod
    def trip_stop_sequence(self, trip_id: str) -> list[StopTime]:
        raise NotImplementedError

    @abstractmethod
    def direct_itineraries(
        self,
        origin_stop_id: str,
        destination_stop_id: str,
        travel_date: date,
        start_time: str,
    ) -> list[Itinerary]:
        raise NotImplementedError

    @abstractmethod
    def one_transfer_itineraries(
        self,
        origin_stop_id: str,
        destination_stop_id: str,
        travel_date: date,
        start_time: str,
    ) -> list[Itinerary]:
        raise NotImplementedError

    @abstractmethod
    def transfer_options(self, stop_id: str) -> list[Transfer]:
        raise NotImplementedError
