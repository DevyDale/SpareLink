# mechanics/views.py — FINAL 2025 NIGERIA (SECURE + MERCHANT CONTROLLED)
from rest_framework import viewsets, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.conf import settings
import requests

from accounts.models import User
from merchant.models import MerchantHub
from .models import MechanicProfile, MechanicBooking
from .serializers import (
    MechanicSerializer,
    MechanicBookingSerializer,
    NearbyMechanicsSerializer
)
from verification.tasks import verify_user_face


# =============================================
# 1. MECHANIC PROFILE CRUD — ONLY MERCHANT ADMIN CAN MANAGE
# =============================================
class MechanicViewSet(viewsets.ModelViewSet):
    queryset = MechanicProfile.objects.select_related('user', 'merchant_hub').all()
    serializer_class = MechanicSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'merchant_admin':
            # Merchant can only see/edit his own mechanics
            return MechanicProfile.objects.filter(merchant_hub=user.merchant_hub)
        elif user.role == 'mechanic':
            # Mechanic can only see his own profile
            return MechanicProfile.objects.filter(user=user)
        return MechanicProfile.objects.none()  # Customers see nothing

    def perform_create(self, serializer):
        user = self.request.user
        if user.role != 'merchant_admin':
            raise permissions.exceptions.PermissionDenied("Only merchant admin can add mechanics")
        serializer.save(merchant_hub=user.merchant_hub)


# =============================================
# 2. UPLOAD PROFILE PICTURE — ONLY THE MECHANIC HIMSELF
# =============================================
class MechanicProfilePictureUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        if user.role != 'mechanic':
            return Response({"error": "Only mechanics can upload profile picture"}, status=403)

        mechanic = get_object_or_404(MechanicProfile, user=user)
        file = request.FILES.get('file')
        if not file:
            return Response({"error": "No file provided"}, status=400)

        # Upload to Supabase
        file_name = f"mechanics/{user.id}/{file.name}"
        bucket = 'profile-pictures'
        url = f"{settings.SUPABASE_URL}/storage/v1/object/{bucket}/{file_name}"

        headers = {
            "apikey": settings.SUPABASE_KEY,
            "Authorization": f"Bearer {settings.SUPABASE_KEY}",
            "Content-Type": file.content_type or "image/jpeg"
        }

        response = requests.put(url, headers=headers, data=file.read())
        if response.status_code not in [200, 201]:
            return Response({"error": "Upload failed", "detail": response.text}, status=500)

        public_url = f"{settings.SUPABASE_URL}/storage/v1/object/public/{bucket}/{file_name}"
        mechanic.profile_picture = public_url
        mechanic.save(update_fields=['profile_picture'])

        # Trigger face verification
        verify_user_face.delay(user.id, public_url)

        return Response({"profile_picture_url": public_url}, status=201)


# =============================================
# 3. GET NEARBY MECHANICS — FOR EMERGENCY MAP
# =============================================
class NearbyMechanicsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        lat = request.data.get('latitude')
        lng = request.data.get('longitude')
        radius_km = request.data.get('radius', 15)

        if not lat or not lng:
            return Response({"error": "Location required"}, status=400)

        from django.contrib.gis.geos import Point
        from django.contrib.gis.db.models.functions import Distance
        from django.contrib.gis.measure import D

        customer_point = Point(float(lng), float(lat), srid=4326)

        mechanics = MechanicProfile.objects.filter(
            status='on_duty',
            merchant_hub__subscription_active=True,
            current_location__isnull=False
        ).annotate(
            distance=Distance('current_location', customer_point)
        ).filter(
            distance__lte=D(km=radius_km)
        ).select_related('user', 'merchant_hub').order_by('distance')

        serializer = NearbyMechanicsSerializer(mechanics, many=True)
        return Response(serializer.data)


# =============================================
# 4. CUSTOMER REQUESTS A SPECIFIC MECHANIC (EMERGENCY)
# =============================================
class RequestEmergencyMechanicView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        customer = request.user
        mechanic_id = request.data.get('mechanic_id')
        car_issue = request.data.get('car_issue')
        lat = request.data.get('latitude')
        lng = request.data.get('longitude')

        if not all([mechanic_id, car_issue, lat, lng]):
            return Response({"error": "Missing required fields"}, status=400)

        mechanic_user = get_object_or_404(User, id=mechanic_id, role='mechanic')
        mechanic_profile = mechanic_user.mechanic_profile

        if mechanic_profile.status != 'on_duty':
            return Response({"error": "Mechanic is currently off duty"}, status=400)

        from django.contrib.gis.geos import Point
        booking = MechanicBooking.objects.create(
            customer=customer,
            merchant_hub=mechanic_profile.merchant_hub,
            preferred_mechanic=mechanic_user,
            service_type='emergency_breakdown',
            car_issue=car_issue,
            car_make_model=request.data.get('car_make_model', 'Unknown'),
            customer_location=Point(float(lng), float(lat), srid=4326),
            customer_address=request.data.get('address', ''),
            is_emergency=True,
            status='requested'
        )

        # Send push to mechanic
        from notifications.push import send_emergency_request_push
        send_emergency_request_push(mechanic_user, booking)

        return Response({
            "message": "Request sent to mechanic",
            "booking_id": booking.id,
            "mechanic_name": mechanic_user.get_full_name()
        }, status=201)


# =============================================
# 5. MECHANIC ACCEPTS OR DECLINES EMERGENCY
# =============================================
class MechanicEmergencyResponseView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, booking_id):
        mechanic = request.user
        if mechanic.role != 'mechanic':
            return Response({"error": "Unauthorized"}, status=403)

        booking = get_object_or_404(
            MechanicBooking,
            id=booking_id,
            preferred_mechanic=mechanic,
            status='requested'
        )

        action = request.data.get('action')  # "accept" or "decline"

        if action == "accept":
            booking.status = 'en_route'
            booking.assigned_mechanic = mechanic
            booking.save()

            from notifications.push import send_mechanic_accepted_push
            send_mechanic_accepted_push(booking.customer, booking)

            return Response({"message": "You are on your way! Customer notified."})

        elif action == "decline":
            booking.status = 'declined_by_mechanic'
            booking.save()

            from notifications.push import send_mechanic_declined_push
            send_mechanic_declined_push(booking.customer, booking)

            return Response({"message": "Request declined"})

        return Response({"error": "Invalid action"}, status=400)