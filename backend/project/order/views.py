# order/views.py
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import Order
from .serializers import OrderSerializer, OrderCreateSerializer
from utils.notifications import (
    notify_merchant_mechanic_response,
    notify_customer_mechanic_response
)
from analytics.tasks import update_merchant_analytics


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().order_by('-created_at')
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return OrderCreateSerializer
        return OrderSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_merchant:
            return Order.objects.filter(merchant=user.merchant_profile)
        elif user.is_mechanic:
            return Order.objects.filter(mechanic__user=user)
        elif user.is_delivery:
            return Order.objects.filter(delivery_person__user=user)
        return Order.objects.filter(customer=user)

    # ==================================================================
    # CREATE ORDER + AUTO-ASSIGN MERCHANT & SALES REP
    # ==================================================================
    def perform_create(self, serializer):
        # Auto-set merchant from product
        product = serializer.validated_data['product']

        # Create order with customer + merchant
        order = serializer.save(
            customer=self.request.user,
            merchant=product.merchant
        )

        # ---------------------------------------------------------
        # AUTO-ASSIGN SALES REP (simple: pick first available)
        # ---------------------------------------------------------
        sales_reps = order.merchant_hub.team_members.filter(
            role='sales_rep',
            is_active=True
        )

        if sales_reps.exists():
            order.sales_rep = sales_reps.first()
            order.status = 'confirmed'
            order.save()

        # Trigger merchant analytics update
        update_merchant_analytics.delay(product.merchant.id)

    # ==================================================================
    # MECHANIC RESPONSE ENDPOINT — ACCEPT / DECLINE / HOLD
    # ==================================================================
    @action(detail=True, methods=['post'], url_path='mechanic-response')
    def mechanic_response(self, request, pk=None):
        """
        Mechanic accepts, declines, or puts job on hold.
        """
        order = self.get_object()

        # Security: Only assigned mechanic can respond
        if not request.user.is_mechanic:
            return Response({"error": "Only mechanics can respond"}, status=403)

        if order.mechanic.user != request.user:
            return Response({"error": "You are not assigned to this order"}, status=403)

        response = request.data.get('response')
        valid_responses = ['accepted', 'declined', 'on_hold']

        if response not in valid_responses:
            return Response({
                "error": "Invalid response",
                "choices": valid_responses
            }, status=400)

        # Apply mechanic response
        order.mechanic_response = response

        if response == "accepted":
            order.status = "mechanic_enroute"
        elif response == "declined":
            order.status = "pending"
            order.mechanic = None  # Free the mechanic
        elif response == "on_hold":
            order.status = "pending"

        order.save()

        # Send notifications
        notify_merchant_mechanic_response(order)
        notify_customer_mechanic_response(order)

        return Response({
            "status": "success",
            "message": f"Job {response}",
            "order_id": order.id,
            "new_status": order.status
        }, status=200)

    # ==================================================================
    # DELIVERY PERSON ACCEPTS ORDER
    # ==================================================================
    @action(detail=True, methods=['post'], url_path='delivery-accept')
    def delivery_accept(self, request, pk=None):
        order = self.get_object()

        if not request.user.is_delivery:
            return Response({"error": "Only delivery personnel can accept"}, status=403)

        if order.delivery_person and order.delivery_person.user != request.user:
            return Response({"error": "Already assigned to another delivery person"}, status=403)

        order.delivery_person = request.user.delivery_profile
        order.status = "in_transit"
        order.save()

        # (Optional) Notifications:
        # notify_merchant_delivery_update(order)
        # notify_customer_delivery_update(order)

        return Response({"status": "success", "message": "Delivery accepted"})

    # ==================================================================
    # MARK ORDER AS DELIVERED
    # ==================================================================
    @action(detail=True, methods=['post'], url_path='mark-delivered')
    def mark_delivered(self, request, pk=None):
        order = self.get_object()

        if order.delivery_person and order.delivery_person.user == request.user:
            order.status = "delivered"
            order.save()
            return Response({"status": "success", "message": "Order marked as delivered"})

        return Response({"error": "Unauthorized"}, status=403)

    # ==================================================================
    # CUSTOMER MARKS ORDER AS COMPLETED
    # ==================================================================
    @action(detail=True, methods=['post'], url_path='mark-completed')
    def mark_completed(self, request, pk=None):
        order = self.get_object()

        if order.customer == request.user or request.user.is_staff:
            order.status = "completed"
            order.save()
            update_merchant_analytics.delay(order.merchant.id)
            return Response({"status": "success", "message": "Order completed"})

        return Response({"error": "Unauthorized"}, status=403)