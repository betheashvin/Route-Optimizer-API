from typing import Dict, List


class FuelCostCalculator:
    """
    Calculates total fuel purchases and trip cost.

    Assumptions
    -----------
    - Vehicle MPG = 10
    - Tank capacity = 50 gallons (500 mile range)
    - Vehicle starts with a full tank.
    """

    MPG = 10.0

    MAX_RANGE = 500.0

    TANK_CAPACITY = MAX_RANGE / MPG

    @classmethod
    def calculate(
        cls,
        total_distance: float,
        fuel_stops: List[Dict],
    ) -> Dict:

        total_cost = 0.0
        purchases = []

        previous_marker = 0.0
        fuel_remaining = cls.TANK_CAPACITY

        for stop in fuel_stops:

            distance_since_last = (
                stop["mile_marker"] - previous_marker
            )

            gallons_used = distance_since_last / cls.MPG

            fuel_remaining -= gallons_used

            gallons_to_buy = cls.TANK_CAPACITY - fuel_remaining

            cost = gallons_to_buy * stop["price"]

            purchases.append(
                {
                    "truckstop_id": stop["id"],
                    "truckstop_name": stop["name"],
                    "city": stop["city"],
                    "state": stop["state"],
                    "price_per_gallon": round(stop["price"], 3),
                    "gallons_purchased": round(gallons_to_buy, 2),
                    "cost": round(cost, 2),
                    "mile_marker": stop["mile_marker"],
                }
            )

            total_cost += cost

            fuel_remaining = cls.TANK_CAPACITY
            previous_marker = stop["mile_marker"]

        # Fuel used after last stop to destination
        remaining_distance = max(0.0, total_distance - previous_marker)

        fuel_remaining -= remaining_distance / cls.MPG

        return {
            "total_distance_miles": round(total_distance, 2),
            "total_gallons_used": round(total_distance / cls.MPG, 2),
            "fuel_cost_usd": round(total_cost, 2),
            "fuel_stops_count": len(fuel_stops),
            "fuel_remaining_gallons": round(max(fuel_remaining, 0), 2),
            "fuel_purchases": purchases,
        }