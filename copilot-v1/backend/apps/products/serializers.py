"""
Serializers for Product management.
"""

from rest_framework import serializers
from .models import Category, Product, ProductImage


class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for Category model.
    """
    children = serializers.SerializerMethodField()
    product_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'description', 'image', 'parent',
            'is_active', 'sort_order', 'children', 'product_count', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']

    def get_children(self, obj):
        """
        Get child categories.
        """
        if obj.children.exists():
            return CategorySerializer(
                obj.children.filter(is_active=True),
                many=True,
                context=self.context
            ).data
        return []

    def get_product_count(self, obj):
        """
        Get count of active products in this category.
        """
        return obj.products.filter(status='active').count()


class ProductImageSerializer(serializers.ModelSerializer):
    """
    Serializer for ProductImage model.
    """
    class Meta:
        model = ProductImage
        fields = [
            'id', 'image', 'alt_text', 'is_primary', 'sort_order', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ProductListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for product lists.
    """
    main_image = serializers.SerializerMethodField()
    category_name = serializers.ReadOnlyField(source='category.name')
    is_on_sale = serializers.ReadOnlyField()
    is_in_stock = serializers.ReadOnlyField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'short_description', 'sku', 'price',
            'compare_price', 'is_on_sale', 'is_in_stock', 'is_featured',
            'category_name', 'main_image', 'created_at'
        ]

    def get_main_image(self, obj):
        """
        Get main product image.
        """
        main_image = obj.images.filter(is_primary=True).first()
        if main_image:
            return ProductImageSerializer(main_image, context=self.context).data
        return None


class ProductDetailSerializer(serializers.ModelSerializer):
    """
    Detailed serializer for single product view.
    """
    images = ProductImageSerializer(many=True, read_only=True)
    category = CategorySerializer(read_only=True)
    is_on_sale = serializers.ReadOnlyField()
    is_in_stock = serializers.ReadOnlyField()
    average_rating = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description', 'short_description',
            'sku', 'category', 'price', 'compare_price', 'quantity',
            'track_inventory', 'is_on_sale', 'is_in_stock', 'status',
            'is_featured', 'images', 'average_rating', 'review_count',
            'created_at', 'updated_at'
        ]

    def get_average_rating(self, obj):
        """
        Get average rating from reviews.
        """
        reviews = obj.reviews.filter(is_approved=True)
        if reviews.exists():
            from django.db.models import Avg
            return reviews.aggregate(Avg('rating'))['rating__avg']
        return None

    def get_review_count(self, obj):
        """
        Get count of approved reviews.
        """
        return obj.reviews.filter(is_approved=True).count()


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating/updating products.
    """
    class Meta:
        model = Product
        fields = [
            'name', 'description', 'short_description', 'sku', 'category',
            'price', 'compare_price', 'quantity', 'track_inventory',
            'status', 'is_featured'
        ]

    def validate_sku(self, value):
        """
        Validate SKU uniqueness.
        """
        instance = getattr(self, 'instance', None)
        if Product.objects.filter(sku=value).exclude(pk=instance.pk if instance else None).exists():
            raise serializers.ValidationError("Product with this SKU already exists.")
        return value