
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from decimal import Decimal
from .models import Cart, CartItem, Order, OrderItem, Payment
from .serializers import (
    CartSerializer, CartItemSerializer, OrderSerializer, OrderDetailSerializer,
    PaymentSerializer
)
from apps.products.models import Product, ProductVariant


class CartDetailView(generics.RetrieveAPIView):
    """Cart detail view"""
    serializer_class = CartSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        cart, created = Cart.objects.get_or_create(user=self.request.user)
        return cart


class CartAddItemView(generics.GenericAPIView):
    """Add item to cart view"""
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id = serializer.validated_data['product_id']
        variant_id = serializer.validated_data.get('variant_id')
        quantity = serializer.validated_data['quantity']

        # Get product and check availability
        product = get_object_or_404(Product, id=product_id, status='published')

        # Get variant if specified
        variant = None
        if variant_id:
            variant = get_object_or_404(ProductVariant, id=variant_id, product=product)
            if not variant.in_stock or variant.stock_quantity < quantity:
                return Response(
                    {'error': 'Not enough stock for this variant'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            if not product.in_stock or product.stock_quantity < quantity:
                return Response(
                    {'error': 'Not enough stock for this product'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Get or create cart
        cart, created = Cart.objects.get_or_create(user=request.user)

        # Get or create cart item
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            variant=variant,
            defaults={'quantity': quantity}
        )

        # Update quantity if item already exists
        if not created:
            cart_item.quantity += quantity
            cart_item.save()

        # Serialize and return updated cart
        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data, status=status.HTTP_200_OK)


class CartUpdateItemView(generics.GenericAPIView):
    """Update cart item quantity view"""
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id = serializer.validated_data['product_id']
        variant_id = serializer.validated_data.get('variant_id')
        quantity = serializer.validated_data['quantity']

        # Get cart
        cart = get_object_or_404(Cart, user=request.user)

        # Get cart item
        try:
            cart_item = CartItem.objects.get(
                cart=cart,
                product_id=product_id,
                variant_id=variant_id
            )
        except CartItem.DoesNotExist:
            return Response(
                {'error': 'Item not found in cart'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Check stock availability
        if cart_item.variant:
            if cart_item.variant.stock_quantity < quantity:
                return Response(
                    {'error': 'Not enough stock for this variant'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            if cart_item.product.stock_quantity < quantity:
                return Response(
                    {'error': 'Not enough stock for this product'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Update quantity
        if quantity <= 0:
            cart_item.delete()
        else:
            cart_item.quantity = quantity
            cart_item.save()

        # Serialize and return updated cart
        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data, status=status.HTTP_200_OK)


class CartRemoveItemView(generics.GenericAPIView):
    """Remove item from cart view"""
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id = serializer.validated_data['product_id']
        variant_id = serializer.validated_data.get('variant_id')

        # Get cart
        cart = get_object_or_404(Cart, user=request.user)

        # Get and delete cart item
        try:
            cart_item = CartItem.objects.get(
                cart=cart,
                product_id=product_id,
                variant_id=variant_id
            )
            cart_item.delete()
        except CartItem.DoesNotExist:
            return Response(
                {'error': 'Item not found in cart'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Serialize and return updated cart
        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data, status=status.HTTP_200_OK)


class CartClearView(generics.GenericAPIView):
    """Clear cart view"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        # Get cart and clear all items
        cart = get_object_or_404(Cart, user=request.user)
        cart.items.all().delete()

        # Serialize and return updated cart
        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data, status=status.HTTP_200_OK)


class OrderListCreateView(generics.ListCreateAPIView):
    """Order list and create view"""
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return OrderSerializer
        return OrderDetailSerializer

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items', 'payments')

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Get cart
        cart = get_object_or_404(Cart, user=request.user)

        if not cart.items.exists():
            return Response(
                {'error': 'Cannot create order with empty cart'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create order
        order = serializer.save(
            user=request.user,
            subtotal=cart.total_price,
            total=cart.total_price  # Will be updated with shipping, tax, etc.
        )

        # Create order items from cart
        for cart_item in cart.items.all():
            product = cart_item.product
            variant = cart_item.variant

            # Create order item
            OrderItem.objects.create(
                order=order,
                product=product,
                variant=variant,
                product_name=product.name,
                product_sku=variant.sku if variant else '',
                variant_name=variant.name if variant else '',
                unit_price=cart_item.unit_price,
                quantity=cart_item.quantity
            )

            # Update stock
            if variant:
                variant.stock_quantity -= cart_item.quantity
                variant.in_stock = variant.stock_quantity > 0
                variant.save()
            else:
                product.stock_quantity -= cart_item.quantity
                product.in_stock = product.stock_quantity > 0
                product.save()

        # Clear cart
        cart.items.all().delete()

        # Return order details
        order_serializer = OrderDetailSerializer(order)
        return Response(order_serializer.data, status=status.HTTP_201_CREATED)


class OrderDetailView(generics.RetrieveAPIView):
    """Order detail view"""
    serializer_class = OrderDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items', 'payments')


class OrderCancelView(generics.GenericAPIView):
    """Cancel order view"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk, *args, **kwargs):
        order = get_object_or_404(Order, pk=pk, user=request.user)

        if order.status not in ['pending', 'processing']:
            return Response(
                {'error': 'Cannot cancel order in current status'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Update order status
        order.status = 'cancelled'
        order.save()

        # Restore stock
        for item in order.items.all():
            if item.variant:
                item.variant.stock_quantity += item.quantity
                item.variant.in_stock = True
                item.variant.save()
            else:
                item.product.stock_quantity += item.quantity
                item.product.in_stock = True
                item.product.save()

        return Response({'message': 'Order cancelled successfully'}, status=status.HTTP_200_OK)


class PaymentView(generics.GenericAPIView):
    """Payment view"""
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order_id = serializer.validated_data['order_id']
        payment_method = serializer.validated_data['payment_method']

        # Get order
        order = get_object_or_404(Order, id=order_id, user=request.user)

        if order.status != 'pending':
            return Response(
                {'error': 'Cannot pay for order in current status'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create payment record
        payment = Payment.objects.create(
            order=order,
            payment_method=payment_method,
            amount=order.total,
            payment_status='pending'
        )

        # In a real application, you would integrate with a payment gateway here
        # For now, we'll just mark the payment as successful

        # Update payment status
        payment.payment_status = 'succeeded'
        payment.save()

        # Update order status
        order.payment_status = 'paid'
        order.status = 'processing'
        order.save()

        return Response({
            'message': 'Payment successful',
            'payment_id': payment.id
        }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def PaymentSuccessView(request):
    """Payment success view"""
    # In a real application, this would handle payment gateway callbacks
    return Response({'message': 'Payment processed successfully'})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def PaymentCancelView(request):
    """Payment cancel view"""
    # In a real application, this would handle payment gateway cancellations
    return Response({'message': 'Payment was cancelled'})
