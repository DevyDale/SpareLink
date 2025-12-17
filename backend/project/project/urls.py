from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # API Routes - CARSPHERE
    path('api/auth/', include('accounts.urls')),
    path('api/ai/', include('ai_verification.urls')),  # NEW: AI Verification
    path('api/products/', include('products.urls')),
    path('api/orders/', include('order.urls')),
    path('api/mechanics/', include('mechanics.urls')),
    path('api/delivery/', include('delivery.urls')),
    path('api/chat/', include('chat.urls')),
    path('api/notifications/', include('notifications.urls')),
    path('api/analytics/', include('analytics.urls')),
    path('api/reviews/', include('reviews.urls')),
    path('api/merchant/', include('merchant.urls')),
    path('api/verification/', include('verification.urls')),
    path('api/payments/', include('payments.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)