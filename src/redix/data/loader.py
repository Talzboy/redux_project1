from __future__ import annotations

import csv
from pathlib import Path

from redix.models import GtfsDataset, Route, ServiceWindow, Stop, StopTime, Transfer, Trip


class GtfsLoader:
    """Load the subset of GTFS entities used by the benchmark scaffold."""

    REQUIRED_FILES = {
        "stops.txt",
        "routes.txt",
        "trips.txt",
        "stop_times.txt",
    }

    def __init__(self, dataset_root: Path) -> None:
        self.dataset_root = dataset_root

    def validate_structure(self) -> list[str]:
        missing = []
        for file_name in sorted(self.REQUIRED_FILES):
            if not (self.dataset_root / file_name).exists():
                missing.append(file_name)
        return missing

    def load(self) -> GtfsDataset:
        missing = self.validate_structure()
        if missing:
            missing_text = ", ".join(missing)
            raise FileNotFoundError(f"GTFS dataset is missing required files: {missing_text}")

        return GtfsDataset(
            stops=self._load_stops(),
            routes=self._load_routes(),
            trips=self._load_trips(),
            stop_times=self._load_stop_times(),
            transfers=self._load_transfers(),
            service_windows=self._load_service_windows(),
        )

    def _read_rows(self, file_name: str) -> list[dict[str, str]]:
        file_path = self.dataset_root / file_name
        if not file_path.exists():
            return []

        with file_path.open("r", encoding="utf-8-sig", newline="") as handle:
            return list(csv.DictReader(handle))

    def _load_stops(self) -> list[Stop]:
        rows = self._read_rows("stops.txt")
        return [
            Stop(
                stop_id=row["stop_id"],
                name=row.get("stop_name", ""),
                latitude=float(row["stop_lat"]),
                longitude=float(row["stop_lon"]),
                parent_station=row.get("parent_station") or None,
            )
            for row in rows
        ]

    def _load_routes(self) -> list[Route]:
        rows = self._read_rows("routes.txt")
        return [
            Route(
                route_id=row["route_id"],
                short_name=row.get("route_short_name", ""),
                long_name=row.get("route_long_name", ""),
                route_type=int(row.get("route_type") or 3),
            )
            for row in rows
        ]

    def _load_trips(self) -> list[Trip]:
        rows = self._read_rows("trips.txt")
        return [
            Trip(
                trip_id=row["trip_id"],
                route_id=row["route_id"],
                service_id=row["service_id"],
                headsign=row.get("trip_headsign", ""),
                shape_id=row.get("shape_id") or None,
            )
            for row in rows
        ]

    def _load_stop_times(self) -> list[StopTime]:
        rows = self._read_rows("stop_times.txt")
        return [
            StopTime(
                trip_id=row["trip_id"],
                stop_id=row["stop_id"],
                arrival_time=row["arrival_time"],
                departure_time=row["departure_time"],
                stop_sequence=int(row["stop_sequence"]),
            )
            for row in rows
        ]

    def _load_transfers(self) -> list[Transfer]:
        rows = self._read_rows("transfers.txt")
        return [
            Transfer(
                from_stop_id=row["from_stop_id"],
                to_stop_id=row["to_stop_id"],
                min_transfer_time=int(row["min_transfer_time"])
                if row.get("min_transfer_time")
                else None,
            )
            for row in rows
        ]

    def _load_service_windows(self) -> list[ServiceWindow]:
        rows = self._read_rows("calendar.txt")
        return [
            ServiceWindow(
                service_id=row["service_id"],
                start_date=row["start_date"],
                end_date=row["end_date"],
                monday=row.get("monday", "0") == "1",
                tuesday=row.get("tuesday", "0") == "1",
                wednesday=row.get("wednesday", "0") == "1",
                thursday=row.get("thursday", "0") == "1",
                friday=row.get("friday", "0") == "1",
                saturday=row.get("saturday", "0") == "1",
                sunday=row.get("sunday", "0") == "1",
            )
            for row in rows
        ]
