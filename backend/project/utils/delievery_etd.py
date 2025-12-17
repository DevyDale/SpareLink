# utils/delivery_eta.py
import googlemaps
from django.conf import settings

gmaps = googlemaps.Client(key=settings.GOOGLE_MAPS_API_KEY)

def calculate_eta(pickup_lat, pickup_lng, dropoff_lat, dropoff_lng):
    try:
        result = gmaps.distance_matrix(
            origins=[(pickup_lat, pickup_lng)],
            destinations=[(dropoff_lat, dropoff_lng)],
            mode="driving",
            traffic_model="best_guess"
        )
        duration = result['rows'][0]['elements'][0]['duration_in_traffic']['text']
        seconds = result['rows'][0]['elements'][0]['duration_in_traffic']['value']
        return duration, seconds

    except Exception:
        # fallback if API fails
        return "25 mins", 1500