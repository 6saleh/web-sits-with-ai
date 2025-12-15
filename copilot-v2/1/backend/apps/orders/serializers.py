
from rest_framework import serializers
from django.db import transaction
from .models import Cart, CartItem, Order, OrderItem, Payment
from apps.products.models import Product, ProductVariant


class CartItemSerializer(serializers.Serializer):
    """Cart item serializer for API requests"""
    product_id = serializers.IntegerField()
    variant_id = serializers.IntegerField(required=False)
    quantity = serializers.IntegerField(min_value=1)


class CartItemDetailSerializer(serializers.ModelSerializer):
    """Cart item serializer for API responses"""
    product_name = serializers.SerializerMethodField()
    product_slug = serializers.SerializerMethodField()
    product_image = serializers.SerializerMethodField()
    variant_name = serializers.SerializerMethodField()
    unit_price = serializers.SerializerMethodField()
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ('id', 'product', 'variant', 'product_name', 'product_slug', 
                  'product_image', 'variant_name', 'quantity', 'unit_price', 'total_price')

    def get_product_name(self, obj):
        return obj.product.name

    def get_product_slug(self, obj):
        return obj.product.slug

    def get_product_image(self, obj):
        # Get primary image of the product
        primary_image = obj.product.images.filter(is_primary=True).first()
        if primary_image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(primary_image.image.url)
            return primary_image.image.url

        # If no primary image, return the first image
        first_image = obj.product.images.first()
        if first_image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(first_image.image.url)
            return first_image.image.url

        return None

    def get_variant_name(self, obj):
        return obj.variant.name if obj.variant else None

    def get_unit_price(self, obj):
        return obj.unit_price

    def get_total_price(self, obj):
        return obj.total_price


class CartSerializer(serializers.ModelSerializer):
    """Cart serializer"""
    items = CartItemDetailSerializer(many=True, read_only=True)
    total_items = serializers.ReadOnlyField()
    total_price = serializers.ReadOnlyField()

    class Meta:
        model = Cart
        fields = ('id', 'user', 'items', 'total_items', 'total_price', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')


class OrderItemSerializer(serializers.ModelSerializer):
    """Order item serializer"""
    product_name = serializers.ReadOnlyField()
    product_slug = serializers.SerializerMethodField()
    product_image = serializers.SerializerMethodField()
    variant_name = serializers.ReadOnlyField()
    total_price = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = ('id', 'product', 'variant', 'product_name', 'product_slug', 
                  'product_image', 'variant_name', 'unit_price', 'quantity', 'total_price')

    def get_product_slug(self, obj):
        return obj.product.slug

    def get_product_image(self, obj):
        # Get primary image of the product
        primary_image = obj.product.images.filter(is_primary=True).first()
        if primary_image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(primary_image.image.url)
            return primary_image.image.url

        # If no primary image, return the first image
        first_image = obj.product.images.first()
        if first_image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(first_image.image.url)
            return first_image.image.url

        return None


class OrderSerializer(serializers.ModelSerializer):
    """Order creation serializer"""
    shipping_address_id = serializers.IntegerField(write_only=True)
    billing_address_id = serializers.IntegerField(write_only=True, required=False)
    shipping_method = serializers.CharField(max_length=100, required=False)
    notes = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Order
        fields = ('shipping_address_id', 'billing_address_id', 'shipping_method', 'notes')

    def validate_shipping_address_id(self, value):
        from apps.accounts.models import Address
        try:
            address = Address.objects.get(id=value, user=self.context['request'].user)
            return address.id
        except Address.DoesNotExist:
            raise serializers.ValidationError("Invalid shipping address")

    def validate_billing_address_id(self, value):
        if not value:
            return None

        from apps.accounts.models import Address
        try:
            address = Address.objects.get(id=value, user=self.context['request'].user)
            return address.id
        except Address.DoesNotExist:
            raise serializers.ValidationError("Invalid billing address")

    def create(self, validated_data):
        shipping_address_id = validated_data.pop('shipping_address_id')
        billing_address_id = validated_data.pop('billing_address_id', None)

        # Get addresses
        from apps.accounts.models import Address
        shipping_address = Address.objects.get(id=shipping_address_id)
        billing_address = None
        if billing_address_id:
            billing_address = Address.objects.get(id=billing_address_id)
        else:
            # Use shipping address as billing address if not provided
            billing_address = shipping_address

        # Create order with addresses
        order = Order.objects.create(
            shipping_address=shipping_address,
            billing_address=billing_address,
            **validated_data
        )

        return order


class OrderDetailSerializer(serializers.ModelSerializer):
    """Order detail serializer"""
    items = OrderItemSerializer(many=True, read_only=True)
    shipping_address = serializers.SerializerMethodField()
    billing_address = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_status_display = serializers.CharField(source='get_payment_status_display', read_only=True)

    class Meta:
        model = Order
        fields = ('id', 'order_number', 'status', 'status_display', 'payment_status', 
                  'payment_status_display', 'shipping_address', 'billing_address', 
                  'shipping_method', 'shipping_cost', 'subtotal', 'tax_amount', 
                  'discount_amount', 'total', 'notes', 'tracking_number', 
                  'created_at', 'updated_at', 'shipped_at', 'delivered_at', 'items')

    def get_shipping_address(self, obj):
        if obj.shipping_address:
            from apps.accounts.serializers import AddressSerializer
            return AddressSerializer(obj.shipping_address).data
        return None

    def get_billing_address(self, obj):
        if obj.billing_address:
            from apps.accounts.serializers import AddressSerializer
            return AddressSerializer(obj.billing_address).data
        return None


class PaymentSerializer(serializers.Serializer):
    """Payment serializer for API requests"""
    order_id = serializers.IntegerField()
    payment_method = serializers.ChoiceField(choices=Payment.PAYMENT_METHOD_CHOICES)

    def validate_order_id(self, value):
        try:
            order = Order.objects.get(id=value, user=self.context['request'].user)
            return order.id
        except Order.DoesNotExist:
            raise serializers.ValidationError("Invalid order")
