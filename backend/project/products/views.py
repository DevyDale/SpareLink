from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Product, ProductImage
from .serializers import ProductSerializer, ProductImageUploadSerializer
from django.conf import settings
import requests

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by('-created_at')
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        merchant = self.request.user.merchant_hub  # <-- Corrected
        serializer.save(merchant=merchant)

def upload_to_supabase_bucket(file, product_id):
    file_name = f"{product_id}/{file.name}"
    url = f"{settings.SUPABASE_URL}/storage/v1/object/product-images/{file_name}"
    headers = {
        "apikey": settings.SUPABASE_KEY,
        "Authorization": f"Bearer {settings.SUPABASE_KEY}"
    }
    response = requests.put(url, headers=headers, data=file.read())
    if response.status_code not in [200, 201]:
        raise Exception(f"Upload failed: {response.text}")
    return f"{settings.SUPABASE_URL}/storage/v1/object/public/product-images/{file_name}"

class ProductImageUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, product_id):
        serializer = ProductImageUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        images = serializer.validated_data['images']

        uploaded_urls = []
        product = Product.objects.get(id=product_id)

        for img in images:
            url = upload_to_supabase_bucket(img, product_id)
            ProductImage.objects.create(product=product, image_url=url)
            uploaded_urls.append(url)

        return Response({"uploaded_urls": uploaded_urls}, status=status.HTTP_201_CREATED)