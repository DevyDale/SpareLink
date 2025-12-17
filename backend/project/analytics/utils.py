# analytics/utils.py
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .serializers import MerchantAnalyticsSerializer

def broadcast_merchant_analytics(merchant):
    analytics = merchant.analytics  # MerchantAnalytics instance
    serializer = MerchantAnalyticsSerializer(analytics)
    
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f'analytics_{merchant.id}',
        {
            'type': 'send_analytics',
            'data': serializer.data
        }
    )