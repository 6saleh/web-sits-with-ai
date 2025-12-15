"""
Serializers for Review management.
"""

from rest_framework import serializers
from .models import Review, ReviewImage, ReviewHelpfulness
from apps.accounts.serializers import UserSerializer


class ReviewImageSerializer(serializers.ModelSerializer):
    """
    Serializer for ReviewImage model.
    """
    class Meta:
        model = ReviewImage
        fields = ['id', 'image', 'caption', 'sort_order', 'created_at']
        read_only_fields = ['id', 'created_at']


class ReviewSerializer(serializers.ModelSerializer):
    """
    Serializer for Review model.
    """
    user = UserSerializer(read_only=True)
    images = ReviewImageSerializer(many=True, read_only=True)
    helpfulness_ratio = serializers.ReadOnlyField()
    is_recent = serializers.ReadOnlyField()

    class Meta:
        model = Review
        fields = [
            'id', 'user', 'title', 'content', 'rating', 'is_verified_purchase',
            'is_approved', 'is_featured', 'helpful_count', 'not_helpful_count',
            'helpfulness_ratio', 'is_recent', 'images',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user', 'is_verified_purchase', 'is_approved', 'is_featured',
            'helpful_count', 'not_helpful_count', 'created_at', 'updated_at'
        ]

    def validate(self, attrs):
        """
        Validate review data.
        """
        request = self.context.get('request')
        product_id = self.context.get('product_id')
        
        if request and product_id:
            # Check if user already reviewed this product
            existing_review = Review.objects.filter(
                product_id=product_id,
                user=request.user
            ).exclude(pk=getattr(self.instance, 'pk', None))
            
            if existing_review.exists():
                raise serializers.ValidationError(
                    "You have already reviewed this product."
                )
        
        return attrs

    def create(self, validated_data):
        """
        Create review with authenticated user and product.
        """
        request = self.context.get('request')
        product_id = self.context.get('product_id')
        
        validated_data['user'] = request.user
        validated_data['product_id'] = product_id
        
        return super().create(validated_data)