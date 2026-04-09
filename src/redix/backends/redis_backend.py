from __future__ import annotations

from datetime import date

from redis import Redis

from redix.backends.base import TripPlanningBackend
from redix.models import Departure, GtfsDataset, Itinerary, Stop, StopTime, Transfer


class RedisBackend(TripPlanningBackend):
    name = "redis"

    def __init__(self, redis_url: str) -> None:
        self.redis_url = redis_url
        self.client: Redis | None = None

    def connect(self) -> None:
        self.client = Redis.from_url(self.redis_url, decode_responses=True)

    def disconnect(self) -> None:
        if self.client is not None:
            self.client.close()
            self.client = None

    def ingest(self, dataset: GtfsDataset) -> None:
        if self.client is None:
            raise RuntimeError("Redis backend is not connected")

        pipeline = self.client.pipeline(transaction=False)
        for stop in dataset.stops:
            key = f"stop:{stop.stop_id}"
            pipeline.hset(
                key,
                mapping={
                    "stop_id": stop.stop_id,
                    "name": stop.name,
                    "latitude": stop.latitude,
                    "longitude": stop.longitude,
                    "parent_station": stop.parent_station or "",
                },
            )
            pipeline.geoadd("stops:geo", (stop.longitude, stop.latitude, stop.stop_id))

        for transfer in dataset.transfers:
            pipeline.rpush(
                f"transfers:{transfer.from_stop_id}",
                f"{transfer.to_stop_id}|{transfer.min_transfer_time or 0}",
            )

        pipeline.execute()

    def nearest_stops(self, latitude: float, longitude: float, radius_meters: int) -> list[Stop]:
        if self.client is None:
            raise RuntimeError("Redis backend is not connected")

        stop_ids = self.client.geosearch(
            "stops:geo",
            longitude=longitude,
            latitude=latitude,
            radius=radius_meters,
            unit="m",
            count=10,
        )
        stops = []
        for stop_id in stop_ids:
            payload = self.client.hgetall(f"stop:{stop_id}")
            if not payload:
                continue
            stops.append(
                Stop(
                    stop_id=payload["stop_id"],
                    name=payload.get("name", ""),
                    latitude=float(payload["latitude"]),
                    longitude=float(payload["longitude"]),
                    parent_station=payload.get("parent_station") or None,
                )
            )
        return stops

    def departures_for_stop(
        self,
        stop_id: str,
        travel_date: date,
        start_time: str,
        end_time: str,
    ) -> list[Departure]:
        _ = travel_date
        _ = end_time
        if self.client is None:
            raise RuntimeError("Redis backend is not connected")
        records = self.client.zrangebyscore(
            f"departures:{stop_id}",
            min=start_time,
            max="+inf",
            start=0,
            num=25,
        )
        departures = []
        for record in records:
            trip_id, route_id, departure_time = record.split("|")
            departures.append(
                Departure(
                    stop_id=stop_id,
                    trip_id=trip_id,
                    route_id=route_id,
                    departure_time=departure_time,
                )
            )
        return departures

    def trip_stop_sequence(self, trip_id: str) -> list[StopTime]:
        if self.client is None:
            raise RuntimeError("Redis backend is not connected")
        rows = self.client.zrange(f"trip:{trip_id}:stops", 0, -1, withscores=True)
        stop_times = []
        for payload, score in rows:
            stop_id, arrival_time, departure_time = payload.split("|")
            stop_times.append(
                StopTime(
                    trip_id=trip_id,
                    stop_id=stop_id,
                    arrival_time=arrival_time,
                    departure_time=departure_time,
                    stop_sequence=int(score),
                )
            )
        return stop_times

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
        if self.client is None:
            raise RuntimeError("Redis backend is not connected")
        rows = self.client.lrange(f"transfers:{stop_id}", 0, -1)
        options = []
        for row in rows:
            to_stop_id, min_transfer_time = row.split("|")
            options.append(
                Transfer(
                    from_stop_id=stop_id,
                    to_stop_id=to_stop_id,
                    min_transfer_time=int(min_transfer_time),
                )
            )
        return options
