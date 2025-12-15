"""
Views for Review management.
"""

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Review, ReviewImage, ReviewHelpfulness
from .serializers import ReviewSerializer, ReviewImageSerializer
from apps.products.models import Product


class ReviewViewSet(viewsets.ModelViewSet):
    """
    ViewSet for review management.
    """
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """
        Return reviews for specific product.
        """
        product_id = self.kwargs.get('product_pk')
        return Review.objects.filter(
            product_id=product_id, 
            is_approved=True
        ).select_related('user').order_by('-created_at')

    def get_serializer_context(self):
        """
        Add product_id to serializer context.
        """
        context = super().get_serializer_context()
        context['product_id'] = self.kwargs.get('product_pk')
        return context

    def perform_create(self, serializer):
        """
        Create review for authenticated user.
        """
        product_id = self.kwargs.get('product_pk')
        serializer.save(
            user=self.request.user,
            product_id=product_id
        )