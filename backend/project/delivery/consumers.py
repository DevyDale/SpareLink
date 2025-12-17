# delivery/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance
from django.utils import timezone

from order.models import Order
from .models import DeliveryProfile
from . import calculate_eta  # your ETA function


class DeliveryTrackingConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.order_id = self.scope['url_route']['kwargs']['order_id']
        self.group_name = f"delivery_tracking_{self.order_id}"

        # Security: only delivery person or customer can connect
        user = self.scope["user"]
        if user.is_anonymous:
            await self.close()
            return

        try:
            self.order = Order.objects.get(id=self.order_id)
        except Order.DoesNotExist:
            await self.close()
            return

        # Allow only customer or assigned delivery person
        if user != self.order.customer.user and user != self.order.delivery_person.user:
            await self.close()
            return

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

        # Send initial data when customer connects
        if hasattr(self.order, 'delivery_person') and self.order.delivery_person:
            delivery = self.order.delivery_person
            if delivery.current_location:
                lat, lng = delivery.current_location.y, delivery.current_location.x
                eta_text, eta_seconds = calculate_eta(
                    lat, lng,
                    self.order.customer.latitude,
                    self.order.customer.longitude
                )
                await self.send(text_data=json.dumps({
                    "type": "initial_location",
                    "lat": lat,
                    "lng": lng,
                    "eta": eta_text,
                    "status": self.order.status
                }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        lat = data.get('lat')
        lng = data.get('lng')

        if not lat or not lng:
            return

        # Save delivery person's current location
        delivery_person = self.order.delivery_person
        if delivery_person:
            delivery_person.current_location = Point(float(lng), float(lat), srid=4326)
            delivery_person.last_seen = timezone.now()
            delivery_person.save()

        # Get customer's location from order
        customer_lat = self.order.customer.latitude
        customer_lng = self.order.customer.longitude

        # Calculate real ETA
        eta_text, eta_seconds = calculate_eta(
            float(lat), float(lng),
            customer_lat, customer_lng
        )

        # Auto detect if delivery is at shop or near customer
        status_update = self.order.status

        # Optional: Auto change status when close to shop or customer
        shop_location = Point(
            self.order.merchant_hub.longitude,
            self.order.merchant_hub.latitude,
            srid=4326
        )
        customer_location = Point(customer_lng, customer_lat, srid=4326)
        current_location = Point(float(lng), float(lat), srid=4326)

        dist_to_shop = Distance(current_location, shop_location).m
        dist_to_customer = Distance(current_location, customer_location).m

        if dist_to_shop < 100 and self.order.status != "at_shop":
            self.order.status = "at_shop"
            self.order.save()
            status_update = "at_shop"

        if dist_to_customer < 100 and self.order.status not in ["delivered", "completed"]:
            self.order.status = "arriving"
            self.order.save()
            status_update = "arriving"

        # Broadcast to everyone watching this order
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "location_update",
                "lat": float(lat),
                "lng": float(lng),
                "eta": eta_text,
                "eta_seconds": eta_seconds,
                "status": status_update,
                "delivery_name": delivery_person.user.get_full_name() or "Delivery Partner"
            }
        )

    # This function receives the broadcast
    async def location_update(self, event):
        await self.send(text_data=json.dumps({
            "type": "location_update",
            "lat": event["lat"],
            "lng": event["lng"],
            "eta": event["eta"],
            "eta_seconds": event.get("eta_seconds", 0),
            "status": event["status"],
            "delivery_name": event.get("delivery_name", "Partner")
        }))