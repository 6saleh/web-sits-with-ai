"""
Serializers for Order management.
"""

from rest_framework import serializers
from django.db import transaction
from .models import Cart, CartItem, Order, OrderItem, Payment
from apps.products.serializers import ProductListSerializer


class CartItemSerializer(serializers.ModelSerializer):
    """
    Serializer for CartItem model.
    """
    product = ProductListSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)
    total_price = serializers.ReadOnlyField()
    unit_price = serializers.ReadOnlyField()

    class Meta:
        model = CartItem
        fields = [
            'id', 'product', 'product_id', 'quantity', 'unit_price',
            'total_price', 'added_at', 'updated_at'
        ]
        read_only_fields = ['id', 'added_at', 'updated_at']

    def validate_quantity(self, value):
        """
        Validate quantity against inventory.
        """
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than 0.")
        return value


class CartSerializer(serializers.ModelSerializer):
    """
    Serializer for Cart model.
    """
    items = CartItemSerializer(many=True, read_only=True)
    total_items = serializers.ReadOnlyField()
    subtotal = serializers.ReadOnlyField()

    class Meta:
        model = Cart
        fields = [
            'id', 'items', 'total_items', 'subtotal', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class OrderItemSerializer(serializers.ModelSerializer):
    """
    Serializer for OrderItem model.
    """
    total_price = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = [
            'id', 'product_name', 'product_sku', 'unit_price', 
            'quantity', 'total_price', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class OrderListSerializer(serializers.ModelSerializer):
    """
    Serializer for order lists.
    """
    item_count = serializers.SerializerMethodField()
    is_paid = serializers.ReadOnlyField()
    can_be_cancelled = serializers.ReadOnlyField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'status', 'payment_status', 'total_amount',
            'item_count', 'is_paid', 'can_be_cancelled', 'created_at'
        ]

    def get_item_count(self, obj):
        """
        Get total number of items in order.
        """
        return sum(item.quantity for item in obj.items.all())


class OrderDetailSerializer(serializers.ModelSerializer):
    """
    Detailed serializer for single order view.
    """
    items = OrderItemSerializer(many=True, read_only=True)
    full_shipping_address = serializers.ReadOnlyField()
    is_paid = serializers.ReadOnlyField()
    can_be_cancelled = serializers.ReadOnlyField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'email', 'phone', 'status', 'payment_status',
            'subtotal', 'tax_amount', 'shipping_cost', 'discount_amount',
            'total_amount', 'notes', 'items', 'full_shipping_address',
            'is_paid', 'can_be_cancelled', 'created_at', 'updated_at'
        ]