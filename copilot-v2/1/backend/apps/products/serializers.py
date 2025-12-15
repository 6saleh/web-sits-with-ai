
from rest_framework import serializers
from .models import Category, Product, ProductImage, ProductVariant


class CategorySerializer(serializers.ModelSerializer):
    """Category serializer"""
    product_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ('id', 'name', 'slug', 'description', 'image', 'product_count', 'is_active')
        read_only_fields = ('id', 'slug')

    def get_product_count(self, obj):
        """Get count of products in this category"""
        return obj.products.filter(status='published').count()


class ProductVariantSerializer(serializers.ModelSerializer):
    """Product variant serializer"""
    current_price = serializers.SerializerMethodField()
    has_discount = serializers.SerializerMethodField()

    class Meta:
        model = ProductVariant
        fields = ('id', 'name', 'sku', 'price', 'discount_price', 'current_price', 
                  'has_discount', 'stock_quantity', 'in_stock', 'color', 'size', 'material')

    def get_current_price(self, obj):
        """Get the current price (discount price if available, otherwise regular price)"""
        return obj.current_price

    def get_has_discount(self, obj):
        """Check if variant has a discount"""
        return obj.has_discount


class ProductImageSerializer(serializers.ModelSerializer):
    """Product image serializer"""
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ('id', 'image', 'image_url', 'alt_text', 'is_primary', 'order')
        read_only_fields = ('id',)

    def get_image_url(self, obj):
        """Get full URL for the image"""
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None


class ProductSerializer(serializers.ModelSerializer):
    """Product list serializer"""
    category_name = serializers.SerializerMethodField()
    primary_image = serializers.SerializerMethodField()
    current_price = serializers.SerializerMethodField()
    has_discount = serializers.SerializerMethodField()
    discount_percentage = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ('id', 'name', 'slug', 'short_description', 'category', 'category_name', 
                  'price', 'discount_price', 'current_price', 'has_discount', 
                  'discount_percentage', 'primary_image', 'is_featured', 'is_new', 'created_at')
        read_only_fields = ('id', 'slug', 'created_at')

    def get_category_name(self, obj):
        """Get category name"""
        return obj.category.name if obj.category else None

    def get_primary_image(self, obj):
        """Get primary image of the product"""
        primary_image = obj.images.filter(is_primary=True).first()
        if primary_image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(primary_image.image.url)
            return primary_image.image.url

        # If no primary image, return the first image
        first_image = obj.images.first()
        if first_image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(first_image.image.url)
            return first_image.image.url

        return None

    def get_current_price(self, obj):
        """Get the current price (discount price if available, otherwise regular price)"""
        return obj.current_price

    def get_has_discount(self, obj):
        """Check if product has a discount"""
        return obj.has_discount

    def get_discount_percentage(self, obj):
        """Calculate discount percentage"""
        return obj.discount_percentage


class ProductDetailSerializer(ProductSerializer):
    """Product detail serializer with full information"""
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    full_description = serializers.CharField(source='description', read_only=True)

    class Meta(ProductSerializer.Meta):
        fields = ProductSerializer.Meta.fields + (
            'description', 'images', 'variants', 'meta_title', 'meta_description'
        )
