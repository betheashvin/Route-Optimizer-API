from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .geocoder import OfflineGeocoder, GeocodingError
from .providers import OpenRouteServiceProvider, RouteProviderError
from .optimizer import FuelOptimizer
from .calculator import FuelCostCalculator


class RouteOptimizerView(APIView):
    """
    POST /api/optimize-route/

    Request
    -------
    {
        "start": "Dallas, TX",
        "finish": "Houston, TX"
    }
    """

    def post(self, request):

        start = request.data.get("start")
        finish = request.data.get("finish")

        if not start or not finish:
            return Response(
                {
                    "error": "Both 'start' and 'finish' are required."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:

            # ---------------------------------------
            # Offline geocoding
            # ---------------------------------------

            start_lon, start_lat = OfflineGeocoder.geocode(start)
            end_lon, end_lat = OfflineGeocoder.geocode(finish)

            # ---------------------------------------
            # Route Provider
            # ---------------------------------------

            route = OpenRouteServiceProvider.get_route(
                start_lon,
                start_lat,
                end_lon,
                end_lat,
            )

            total_distance_miles = (
                route["distance_meters"] * 0.000621371
            )

            geometry = route["geometry"]

            # ---------------------------------------
            # Fuel Planning
            # ---------------------------------------

            optimizer = FuelOptimizer()

            fuel_stops = optimizer.find_fuel_stops(
                geometry
            )

            # ---------------------------------------
            # Fuel Cost
            # ---------------------------------------

            fuel_summary = FuelCostCalculator.calculate(
                total_distance_miles,
                fuel_stops,
            )

            payload = {
                "start_location": start,
                "finish_location": finish,
                "route": {
                    "distance_miles": round(total_distance_miles, 2),
                    "duration_seconds": round(route["duration_seconds"], 2),
                    "coordinates": geometry[:500],
                },
                "fuel": {
                    **fuel_summary,
                    "stops": fuel_stops,
                },
            }

            return Response(
                payload,
                status=status.HTTP_200_OK,
            )

        except GeocodingError as e:

            return Response(
                {
                    "error": str(e)
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        except RouteProviderError as e:

            return Response(
                {
                    "error": str(e)
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        except Exception as e:

            return Response(
                {
                    "error": "Unexpected server error.",
                    "details": str(e),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )