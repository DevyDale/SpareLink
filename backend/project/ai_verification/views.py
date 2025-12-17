# ai_verification/views.py - API Views for AI Verification
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q

from .models import VerificationRecord, ReputationScore, AIFlag
from .serializers import (
    VerificationRecordSerializer, 
    ReputationScoreSerializer, 
    AIFlagSerializer,
    DocumentVerificationRequestSerializer
)
from .tasks import process_document_verification, monitor_user_reputation


class VerificationViewSet(viewsets.ModelViewSet):
    """Manage document verifications"""
    queryset = VerificationRecord.objects.all()
    serializer_class = VerificationRecordSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        # Admins see all
        if user.is_staff or user.role == 'merchant_admin':
            return self.queryset
        
        # Users see only their own
        return self.queryset.filter(user=user)
    
    @action(detail=False, methods=['post'])
    def submit_document(self, request):
        """Submit document for verification"""
        serializer = DocumentVerificationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Create verification record
        verification = VerificationRecord.objects.create(
            user=request.user,
            verification_type='document',
            document_url=serializer.validated_data['document_url'],
            document_type=serializer.validated_data['document_type'],
            status='pending'
        )
        
        # Trigger async processing
        process_document_verification.delay(verification.id)
        
        return Response({
            'message': 'Document submitted for verification',
            'verification_id': verification.id,
            'status': 'pending'
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve verification (Admin only)"""
        if not request.user.is_staff:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        verification = self.get_object()
        verification.approve(reviewed_by=request.user)
        
        return Response({
            'message': 'Verification approved',
            'verification': VerificationRecordSerializer(verification).data
        })
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject verification (Admin only)"""
        if not request.user.is_staff:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        reason = request.data.get('reason', 'Did not meet requirements')
        verification = self.get_object()
        verification.reject(reason=reason, reviewed_by=request.user)
        
        return Response({
            'message': 'Verification rejected',
            'verification': VerificationRecordSerializer(verification).data
        })


class ReputationViewSet(viewsets.ReadOnlyModelViewSet):
    """View reputation scores"""
    queryset = ReputationScore.objects.all()
    serializer_class = ReputationScoreSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        # Admins and merchant admins see all
        if user.is_staff or user.role == 'merchant_admin':
            return self.queryset
        
        # Users see only their own
        return self.queryset.filter(user=user)
    
    @action(detail=False, methods=['get'])
    def my_reputation(self, request):
        """Get current user's reputation"""
        reputation, created = ReputationScore.objects.get_or_create(user=request.user)
        serializer = self.get_serializer(reputation)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def trigger_monitoring(self, request, pk=None):
        """Trigger AI monitoring for user (Admin only)"""
        if not request.user.is_staff:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        reputation = self.get_object()
        task = monitor_user_reputation.delay(reputation.user.id)
        
        return Response({
            'message': 'Monitoring triggered',
            'task_id': task.id
        })


class AIFlagViewSet(viewsets.ReadOnlyModelViewSet):
    """View and manage AI flags"""
    queryset = AIFlag.objects.all()
    serializer_class = AIFlagSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        # Admins see all
        if user.is_staff:
            return self.queryset
        
        # Merchant admins see flags for their team
        if user.role == 'merchant_admin' and hasattr(user, 'merchant_hub'):
            team_members = user.merchant_hub.team_members.all()
            return self.queryset.filter(user__in=team_members)
        
        # Users see only their own
        return self.queryset.filter(user=user)
    
    @action(detail=False, methods=['get'])
    def unresolved(self, request):
        """Get all unresolved flags"""
        flags = self.get_queryset().filter(is_resolved=False)
        serializer = self.get_serializer(flags, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        """Resolve a flag (Admin only)"""
        if not request.user.is_staff:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        flag = self.get_object()
        action_taken = request.data.get('action', 'Reviewed and resolved')
        flag.resolve(action=action_taken, resolved_by=request.user)
        
        return Response({
            'message': 'Flag resolved',
            'flag': AIFlagSerializer(flag).data
        })
