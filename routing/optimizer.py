from .services import FuelRegistry
from .utils import calculate_haversine_distance


class FuelOptimizer:
    """
    Determines optimal fuel stops along a driving route.

    Assumptions
    -----------
    - Vehicle range: 500 miles
    - Refuel when remaining range <= reserve
    - Choose cheapest station within search radius
    """

    MAX_RANGE = 500.0
    RESERVE_RANGE = 80.0
    SEARCH_RADIUS = 30.0

    def __init__(self):
        self.registry = FuelRegistry.get_instance()

    def find_fuel_stops(self, coordinates):
        """
        Parameters
        ----------
        coordinates : list
            [[lon, lat], [lon, lat], ...]

        Returns
        -------
        list
            Fuel stop dictionaries.
        """

        remaining_range = self.MAX_RANGE
        cumulative_miles = 0.0

        previous_station = None
        fuel_stops = []

        for i in range(1, len(coordinates)):

            prev_lon, prev_lat = coordinates[i - 1]
            curr_lon, curr_lat = coordinates[i]

            segment = calculate_haversine_distance(
                prev_lat,
                prev_lon,
                curr_lat,
                curr_lon,
            )

            cumulative_miles += segment
            remaining_range -= segment

            if remaining_range > self.RESERVE_RANGE:
                continue

            station = self.registry.find_cheapest_nearby(
                curr_lat,
                curr_lon,
                max_miles=self.SEARCH_RADIUS,
            )

            print(type(station))
            print(station)

            if station is None:
                continue

            if (
                previous_station is not None
                and station["id"] == previous_station["id"]
            ):
                continue

            stop = station.copy()
            stop["mile_marker"] = round(cumulative_miles, 2)

            fuel_stops.append(stop)

            previous_station = station

            # refill tank
            remaining_range = self.MAX_RANGE

        return fuel_stops