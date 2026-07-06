from geonamescache import GeonamesCache


class GeocodingError(Exception):
    pass


class OfflineGeocoder:
    """
    Offline US city geocoder.

    Supports input like:
        Dallas, TX
        Seattle, WA
        Miami, FL
    """

    _cities = {}

    STATE_MAP = {
        "ALABAMA": "AL",
        "ALASKA": "AK",
        "ARIZONA": "AZ",
        "ARKANSAS": "AR",
        "CALIFORNIA": "CA",
        "COLORADO": "CO",
        "CONNECTICUT": "CT",
        "DELAWARE": "DE",
        "FLORIDA": "FL",
        "GEORGIA": "GA",
        "HAWAII": "HI",
        "IDAHO": "ID",
        "ILLINOIS": "IL",
        "INDIANA": "IN",
        "IOWA": "IA",
        "KANSAS": "KS",
        "KENTUCKY": "KY",
        "LOUISIANA": "LA",
        "MAINE": "ME",
        "MARYLAND": "MD",
        "MASSACHUSETTS": "MA",
        "MICHIGAN": "MI",
        "MINNESOTA": "MN",
        "MISSISSIPPI": "MS",
        "MISSOURI": "MO",
        "MONTANA": "MT",
        "NEBRASKA": "NE",
        "NEVADA": "NV",
        "NEW HAMPSHIRE": "NH",
        "NEW JERSEY": "NJ",
        "NEW MEXICO": "NM",
        "NEW YORK": "NY",
        "NORTH CAROLINA": "NC",
        "NORTH DAKOTA": "ND",
        "OHIO": "OH",
        "OKLAHOMA": "OK",
        "OREGON": "OR",
        "PENNSYLVANIA": "PA",
        "RHODE ISLAND": "RI",
        "SOUTH CAROLINA": "SC",
        "SOUTH DAKOTA": "SD",
        "TENNESSEE": "TN",
        "TEXAS": "TX",
        "UTAH": "UT",
        "VERMONT": "VT",
        "VIRGINIA": "VA",
        "WASHINGTON": "WA",
        "WEST VIRGINIA": "WV",
        "WISCONSIN": "WI",
        "WYOMING": "WY",
    }

    @classmethod
    def _load(cls):

        if cls._cities:
            return

        gc = GeonamesCache()

        for city in gc.get_cities().values():

            if city["countrycode"] != "US":
                continue

            key = (
                city["name"].lower(),
                city["admin1code"].upper()
            )

            cls._cities[key] = (
                float(city["longitude"]),
                float(city["latitude"])
            )

    @classmethod
    def geocode(cls, location):

        cls._load()

        if "," not in location:
            raise GeocodingError(
                "Location must be formatted like 'Dallas, TX'"
            )

        city, state = [x.strip() for x in location.split(",", 1)]

        state = state.upper()

        if len(state) > 2:
            state = cls.STATE_MAP.get(state)

        key = (
            city.lower(),
            state
        )

        coords = cls._cities.get(key)

        coords = cls._cities.get(key)

        if coords:
            return coords

        # Fallback: allow partial city name match
        city_lower = city.lower()

        for (stored_city, stored_state), stored_coords in cls._cities.items():
            if stored_state != state:
                continue

            if city_lower in stored_city or stored_city in city_lower:
                return stored_coords

        raise GeocodingError(
            f"Could not locate '{location}'"
            )