from __future__ import annotations

from datetime import date

from pymongo import ASCENDING, GEOSPHERE, MongoClient

from redix.backends.base import TripPlanningBackend
from redix.models import Departure, GtfsDataset, Itinerary, Stop, StopTime, Transfer


class MongoDbBackend(TripPlanningBackend):
    name = "mongodb"

    def __init__(self, mongodb_url: str, database_name: str) -> None:
        self.mongodb_url = mongodb_url
        self.database_name = database_name
        self.client: MongoClient | None = None
        self.database = None

    def connect(self) -> None:
        self.client = MongoClient(self.mongodb_url)
        self.database = self.client[self.database_name]
        self.database.stops.create_index([("location", GEOSPHERE)])
        self.database.stop_times.create_index(
            [("stop_id", ASCENDING), ("departure_time", ASCENDING)]
        )
        self.database.stop_times.create_index(
            [("trip_id", ASCENDING), ("stop_sequence", ASCENDING)]
        )
        self.database.transfers.create_index([("from_stop_id", ASCENDING)])

    def disconnect(self) -> None:
        if self.client is not None:
            self.client.close()
            self.client = None
            self.database = None

    def ingest(self, dataset: GtfsDataset) -> None:
        if self.database is None:
            raise RuntimeError("MongoDB backend is not connected")

        if dataset.stops:
            self.database.stops.delete_many({})
            self.database.stops.insert_many(
                [
                    {
                        "stop_id": stop.stop_id,
                        "name": stop.name,
                        "parent_station": stop.parent_station,
                        "location": {
                            "type": "Point",
                            "coordinates": [stop.longitude, stop.latitude],
                        },
                    }
                    for stop in dataset.stops
                ]
            )

        if dataset.stop_times:
            self.database.stop_times.delete_many({})
            self.database.stop_times.insert_many(
                [
                    {
                        "trip_id": row.trip_id,
                        "stop_id": row.stop_id,
                        "arrival_time": row.arrival_time,
                        "departure_time": row.departure_time,
                        "stop_sequence": row.stop_sequence,
                    }
                    for row in dataset.stop_times
                ]
            )

        if dataset.transfers:
            self.database.transfers.delete_many({})
            self.database.transfers.insert_many(
                [
                    {
                        "from_stop_id": transfer.from_stop_id,
                        "to_stop_id": transfer.to_stop_id,
                        "min_transfer_time": transfer.min_transfer_time,
                    }
                    for transfer in dataset.transfers
                ]
            )

    def nearest_stops(self, latitude: float, longitude: float, radius_meters: int) -> list[Stop]:
        if self.database is None:
            raise RuntimeError("MongoDB backend is not connected")

        rows = self.database.stops.find(
            {
                "location": {
                    "$near": {
                        "$geometry": {
                            "type": "Point",
                            "coordinates": [longitude, latitude],
                        },
                        "$maxDistance": radius_meters,
                    }
                }
            }
        ).limit(10)

        return [
            Stop(
                stop_id=row["stop_id"],
                name=row.get("name", ""),
                latitude=row["location"]["coordinates"][1],
                longitude=row["location"]["coordinates"][0],
                parent_station=row.get("parent_station"),
            )
            for row in rows
        ]

    def departures_for_stop(
        self,
        stop_id: str,
        travel_date: date,
        start_time: str,
        end_time: str,
    ) -> list[Departure]:
        _ = travel_date
        if self.database is None:
            raise RuntimeError("MongoDB backend is not connected")

        rows = self.database.stop_times.find(
            {
                "stop_id": stop_id,
                "departure_time": {"$gte": start_time, "$lte": end_time},
            }
        ).limit(25)
        return [
            Departure(
                stop_id=row["stop_id"],
                trip_id=row["trip_id"],
                route_id=row.get("route_id", ""),
                departure_time=row["departure_time"],
            )
            for row in rows
        ]

    def trip_stop_sequence(self, trip_id: str) -> list[StopTime]:
        if self.database is None:
            raise RuntimeError("MongoDB backend is not connected")

        rows = self.database.stop_times.find({"trip_id": trip_id}).sort("stop_sequence", ASCENDING)
        return [
            StopTime(
                trip_id=row["trip_id"],
                stop_id=row["stop_id"],
                arrival_time=row["arrival_time"],
                departure_time=row["departure_time"],
                stop_sequence=row["stop_sequence"],
            )
            for row in rows
        ]

    def direct_itineraries(
        self,
        origin_stop_id: str,
        destination_stop_id: str,
        travel_date: date,
        start_time: str,
    ) -> list[Itinerary]:
        _ = origin_stop_id
        _ = destination_stop_id
        _ = travel_date
        _ = start_time
        return []

    def one_transfer_itineraries(
        self,
        origin_stop_id: str,
        destination_stop_id: str,
        travel_date: date,
        start_time: str,
    ) -> list[Itinerary]:
        _ = origin_stop_id
        _ = destination_stop_id
        _ = travel_date
        _ = start_time
        return []

    def transfer_options(self, stop_id: str) -> list[Transfer]:
        if self.database is None:
            raise RuntimeError("MongoDB backend is not connected")

        rows = self.database.transfers.find({"from_stop_id": stop_id})
        return [
            Transfer(
                from_stop_id=row["from_stop_id"],
                to_stop_id=row["to_stop_id"],
                min_transfer_time=row.get("min_transfer_time"),
            )
            for row in rows
        ]
