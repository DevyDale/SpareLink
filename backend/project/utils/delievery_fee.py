# utils/delivery_fee.py
from geopy.distance import geodesic

def calculate_delivery_fee(shop_lat, shop_lng, cust_lat, cust_lng):
    if not all([shop_lat, shop_lng, cust_lat, cust_lng]):
        return 2000
    
    distance = geodesic((shop_lat, shop_lng), (cust_lat, cust_lng)).km
    if distance <= 5:
        return 2000
    elif distance <= 10:
        return 3000
    elif distance <= 20:
        return 4500
    else:
        return 6000