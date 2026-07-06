import logging
import os
from typing import Dict, List, Optional

import geonamescache
import pandas as pd
from scipy.spatial import KDTree

logger = logging.getLogger(__name__)


class FuelRegistry:
    """
    Loads the truck stop dataset once and builds a KDTree for fast
    nearest-neighbour searches.

    Singleton because the CSV never changes during runtime.
    """

    _instance: "FuelRegistry | None" = None

    MILES_PER_DEGREE = 69.0

    @classmethod
    def get_instance(cls, csv_path="fuel-prices.csv"):
        if cls._instance is None:
            cls._instance = cls(csv_path)
        return cls._instance

    def __init__(self, csv_path: str):

        from pathlib import Path

        csv_path = Path(csv_path)

        if not csv_path.exists():
            raise FileNotFoundError(f"Fuel price file not found: {csv_path}")

        logger.info("Loading truck stop dataset...")

        gc = geonamescache.GeonamesCache()

        geo_lookup = {}

        for city in gc.get_cities().values():

            if city["countrycode"] != "US":
                continue

            key = (
                city["name"].strip().lower(),
                city["admin1code"].strip().upper(),
            )

            geo_lookup[key] = (
                float(city["latitude"]),
                float(city["longitude"]),
            )

        df = pd.read_csv(csv_path)
        df.columns = [c.strip() for c in df.columns]

        self.stations: List[Dict] = []
        coords = []

        skipped = 0

        for _, row in df.iterrows():

            key = (
            str(row["City"]).strip().lower(),
            str(row["State"]).strip().upper(),
            )

            location = geo_lookup.get(key)

            if location is None:
               skipped += 1
               continue

            lat, lon = location

            station = {
                "id": int(row["OPIS Truckstop ID"]),
                "name": str(row["Truckstop Name"]),
                "address": str(row["Address"]),
                "city": str(row["City"]).strip(),
                "state": str(row["State"]).strip().upper(),
                "rack_id": int(row["Rack ID"]),
                "price": float(row["Retail Price"]),
                "latitude": lat,
                "longitude": lon,
            }
      
            self.stations.append(station)
            coords.append([lat, lon])
            
        if not coords:
            raise RuntimeError("No stations could be loaded.")

        self.tree = KDTree(coords)

        logger.info(
            "Loaded %d stations (%d skipped).",
            len(self.stations),
            skipped,
        )

    def find_nearby_stations(
        self,
        latitude: float,
        longitude: float,
        max_miles: float = 50,
    ) -> List[Dict]:
        """
        Returns all nearby stations sorted by fuel price.
        """

        radius = max_miles / self.MILES_PER_DEGREE

        indices = self.tree.query_ball_point(
            [latitude, longitude],
            radius,
        )

        if not indices:

            _, nearest = self.tree.query(
                [latitude, longitude],
                k=1,
            )

            return [self.stations[int(nearest)]]

        stations = [self.stations[i] for i in indices]

        stations.sort(key=lambda s: s["price"])

        return stations

    def find_cheapest_nearby(
        self,
        latitude: float,
        longitude: float,
        max_miles: float = 50,
    ) -> Optional[Dict]:
        """
        Convenience wrapper returning the cheapest nearby station.
        """

        stations = self.find_nearby_stations(
            latitude,
            longitude,
            max_miles,
        )

        if not stations:
            return None

        return stations[0]