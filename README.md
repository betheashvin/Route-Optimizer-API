# Route Optimizer API

A Django REST API that calculates a driving route between two locations in the United States, recommends cost-effective refueling stops using the supplied fuel price dataset, and estimates the total fuel cost.

## Features

* Driving route calculation using OpenRouteService
* Offline geocoding for US cities
* Fast nearest fuel station lookup using a KDTree
* Route response caching to reduce external API calls
* Fuel cost estimation assuming:

  * Vehicle range: **500 miles**
  * Fuel economy: **10 miles per gallon**
* Modular architecture separating routing, fuel optimization, and cost calculation

---

## Tech Stack

* Python 3.13
* Django
* Django REST Framework
* OpenRouteService API
* SciPy (KDTree)
* Pandas
* GeoNamesCache

---

## Project Structure

```
routing/
├── calculator.py     # Fuel cost calculations
├── geocoder.py       # Offline US city lookup
├── optimizer.py      # Fuel stop selection
├── providers.py      # Routing provider integration
├── services.py       # Fuel station registry & KDTree
├── utils.py          # Distance calculations
├── views.py          # API endpoint
```

---

## Installation

Clone the repository.

Install the dependencies.

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root.

```text
ORS_API_KEY=your_openrouteservice_api_key
```

Apply Django migrations.

```bash
python manage.py migrate
```

Run the development server.

```bash
python manage.py runserver
```

---

## API

### Endpoint

```
POST /api/optimize-route/
```

### Request

```json
{
    "start": "New York, NY",
    "finish": "Los Angeles, CA"
}
```

### Example Response

The response includes:

* Route distance
* Estimated travel duration
* Recommended fuel stops
* Fuel purchases
* Total fuel consumption
* Estimated fuel cost

---

## Design Notes

The supplied truck stop dataset does not include latitude and longitude values. To avoid geocoding thousands of addresses, the application uses an offline GeoNames dataset to map truck stops to their corresponding city coordinates. This allows spatial indexing with a KDTree while keeping fuel station searches fully local.

Only the routing request requires an external API call. Route responses are cached to reduce repeated requests for identical routes.

---

## Assumptions

* Input locations are provided as **City, State** (for example, `Dallas, TX`).
* Vehicle maximum driving range is **500 miles**.
* Fuel economy is **10 MPG**.
* Fuel stations are selected from the supplied dataset.
* Truck stop coordinates are approximated using their city location because exact coordinates are not available in the dataset.

---

## Notes

This project was completed as part of the Spotter Backend Django coding assessment.
