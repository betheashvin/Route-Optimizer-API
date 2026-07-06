import requests
import polyline

from django.conf import settings
from django.core.cache import cache


class RouteProviderError(Exception):
    pass


class OpenRouteServiceProvider:
    """
    OpenRouteService routing provider.

    Returns a normalized route object:
    {
        distance_meters,
        duration_seconds,
        geometry -> [[lon, lat], [lon, lat], ...]
    }
    """

    BASE_URL = "https://api.openrouteservice.org/v2/directions/driving-car"

    @classmethod
    def get_route(cls, start_lon, start_lat, end_lon, end_lat):

        cache_key = (
            f"route:"
            f"{round(start_lat,4)}:"
            f"{round(start_lon,4)}:"
            f"{round(end_lat,4)}:"
            f"{round(end_lon,4)}"
        )

        cached = cache.get(cache_key)
        if cached:
            return cached

        headers = {
            "Authorization": settings.ORS_API_KEY,
            "Content-Type": "application/json",
        }

        payload = {
            "coordinates": [
                [start_lon, start_lat],
                [end_lon, end_lat],
            ],
            "instructions": False,
        }

        try:

            response = requests.post(
                cls.BASE_URL,
                headers=headers,
                json=payload,
                timeout=15,
            )

            response.raise_for_status()

            data = response.json()

        except requests.RequestException as e:
            raise RouteProviderError(f"Routing API failed: {e}")

        try:

            route = data["routes"][0]

            encoded_geometry = route["geometry"]

            # Decode encoded ORS polyline into (lat, lon)
            decoded = polyline.decode(encoded_geometry)

            # Convert into [lon, lat]
            geometry = [
                [lon, lat]
                for lat, lon in decoded
            ]

            result = {
                "distance_meters": route["summary"]["distance"],
                "duration_seconds": route["summary"]["duration"],
                "geometry": geometry,
            }

        except Exception as e:
            raise RouteProviderError("Unexpected routing response.")

        cache.set(cache_key, result, timeout=3600)

        return result