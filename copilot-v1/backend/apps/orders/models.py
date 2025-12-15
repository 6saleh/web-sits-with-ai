"""
Order-related models for the e-commerce platform.
"""

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _
import uuid


class Cart(models.Model):
    """
    Shopping cart model.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='cart'
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        db_table = 'carts'
        verbose_name = _('Cart')
        verbose_name_plural = _('Carts')

    def __str__(self):
        return f"Cart for {self.user.email}"

    @property
    def total_items(self):
        """Get total number of items in cart."""
        return sum(item.quantity for item in self.items.all())

    @property
    def subtotal(self):
        """Calculate cart subtotal."""
        return sum(item.total_price for item in self.items.all())


class CartItem(models.Model):
    """
    Items in shopping cart.
    """
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items'
    )
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE
    )
    quantity = models.PositiveIntegerField(
        _('quantity'),
        validators=[MinValueValidator(1)]
    )
    added_at = models.DateTimeField(_('added at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        db_table = 'cart_items'
        verbose_name = _('Cart Item')
        verbose_name_plural = _('Cart Items')
        unique_together = ['cart', 'product']

    def __str__(self):
        return f"{self.quantity}x {self.product.name}"

    @property
    def unit_price(self):
        """Get the unit price of the product."""
        return self.product.price

    @property
    def total_price(self):
        """Calculate total price for this cart item."""
        return self.unit_price * self.quantity


class Order(models.Model):
    """
    Customer order model.
    """
    ORDER_STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('confirmed', _('Confirmed')),
        ('processing', _('Processing')),
        ('shipped', _('Shipped')),
        ('delivered', _('Delivered')),
        ('cancelled', _('Cancelled')),
        ('refunded', _('Refunded')),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('processing', _('Processing')),
        ('completed', _('Completed')),
        ('failed', _('Failed')),
        ('refunded', _('Refunded')),
    ]

    # Order identification
    order_number = models.CharField(
        _('order number'),
        max_length=50,
        unique=True,
        editable=False
    )
    
    # Customer information
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='orders'
    )
    email = models.EmailField(_('email address'))
    phone = models.CharField(_('phone number'), max_length=20, blank=True)
    
    # Shipping address
    shipping_first_name = models.CharField(_('shipping first name'), max_length=50)
    shipping_last_name = models.CharField(_('shipping last name'), max_length=50)
    shipping_company = models.CharField(_('shipping company'), max_length=100, blank=True)
    shipping_address_line_1 = models.CharField(_('shipping address line 1'), max_length=255)
    shipping_address_line_2 = models.CharField(_('shipping address line 2'), max_length=255, blank=True)
    shipping_city = models.CharField(_('shipping city'), max_length=100)
    shipping_state = models.CharField(_('shipping state'), max_length=100)
    shipping_postal_code = models.CharField(_('shipping postal code'), max_length=20)
    shipping_country = models.CharField(_('shipping country'), max_length=100)
    
    # Billing address
    billing_first_name = models.CharField(_('billing first name'), max_length=50)
    billing_last_name = models.CharField(_('billing last name'), max_length=50)
    billing_company = models.CharField(_('billing company'), max_length=100, blank=True)
    billing_address_line_1 = models.CharField(_('billing address line 1'), max_length=255)
    billing_address_line_2 = models.CharField(_('billing address line 2'), max_length=255, blank=True)
    billing_city = models.CharField(_('billing city'), max_length=100)
    billing_state = models.CharField(_('billing state'), max_length=100)
    billing_postal_code = models.CharField(_('billing postal code'), max_length=20)
    billing_country = models.CharField(_('billing country'), max_length=100)
    
    # Order totals
    subtotal = models.DecimalField(
        _('subtotal'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    tax_amount = models.DecimalField(
        _('tax amount'),
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )
    shipping_cost = models.DecimalField(
        _('shipping cost'),
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )
    discount_amount = models.DecimalField(
        _('discount amount'),
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )
    total_amount = models.DecimalField(
        _('total amount'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    
    # Status tracking
    status = models.CharField(
        _('order status'),
        max_length=20,
        choices=ORDER_STATUS_CHOICES,
        default='pending'
    )
    payment_status = models.CharField(
        _('payment status'),
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending'
    )
    
    # Additional information
    notes = models.TextField(_('order notes'), blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    shipped_at = models.DateTimeField(_('shipped at'), null=True, blank=True)
    delivered_at = models.DateTimeField(_('delivered at'), null=True, blank=True)

    class Meta:
        db_table = 'orders'
        verbose_name = _('Order')
        verbose_name_plural = _('Orders')
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.order_number}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            # Generate unique order number
            self.order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    @property
    def full_shipping_address(self):
        """Get formatted shipping address."""
        parts = [
            f"{self.shipping_first_name} {self.shipping_last_name}",
            self.shipping_company,
            self.shipping_address_line_1,
            self.shipping_address_line_2,
            f"{self.shipping_city}, {self.shipping_state} {self.shipping_postal_code}",
            self.shipping_country
        ]
        return '\n'.join(filter(None, parts))

    @property
    def can_be_cancelled(self):
        """Check if order can be cancelled."""
        return self.status in ['pending', 'confirmed']

    @property
    def is_paid(self):
        """Check if order is paid."""
        return self.payment_status == 'completed'


class OrderItem(models.Model):
    """
    Items in an order.
    """
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.PROTECT
    )
    
    # Product details at time of order (in case product changes later)
    product_name = models.CharField(_('product name'), max_length=200)
    product_sku = models.CharField(_('product SKU'), max_length=100)
    unit_price = models.DecimalField(
        _('unit price'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    quantity = models.PositiveIntegerField(
        _('quantity'),
        validators=[MinValueValidator(1)]
    )
    
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)

    class Meta:
        db_table = 'order_items'
        verbose_name = _('Order Item')
        verbose_name_plural = _('Order Items')

    def __str__(self):
        return f"{self.quantity}x {self.product_name} (Order #{self.order.order_number})"

    @property
    def total_price(self):
        """Calculate total price for this order item."""
        return self.unit_price * self.quantity

    def save(self, *args, **kwargs):
        # Store product details at time of order
        if not self.product_name:
            self.product_name = self.product.name
        if not self.product_sku:
            self.product_sku = self.product.sku
        if not self.unit_price:
            self.unit_price = self.product.price
        super().save(*args, **kwargs)


class Payment(models.Model):
    """
    Payment tracking model.
    """
    PAYMENT_METHOD_CHOICES = [
        ('stripe', _('Stripe')),
        ('paypal', _('PayPal')),
        ('bank_transfer', _('Bank Transfer')),
        ('cash_on_delivery', _('Cash on Delivery')),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('processing', _('Processing')),
        ('completed', _('Completed')),
        ('failed', _('Failed')),
        ('cancelled', _('Cancelled')),
        ('refunded', _('Refunded')),
    ]

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='payments'
    )
    
    # Payment details
    payment_method = models.CharField(
        _('payment method'),
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES
    )
    transaction_id = models.CharField(
        _('transaction ID'),
        max_length=100,
        blank=True,
        help_text=_('External payment provider transaction ID')
    )
    amount = models.DecimalField(
        _('payment amount'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    currency = models.CharField(
        _('currency'),
        max_length=3,
        default='USD'
    )
    
    # Status and tracking
    status = models.CharField(
        _('payment status'),
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending'
    )
    
    # Additional data (JSON field for payment provider specific data)
    metadata = models.JSONField(
        _('payment metadata'),
        default=dict,
        blank=True,
        help_text=_('Additional payment data from payment provider')
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    processed_at = models.DateTimeField(_('processed at'), null=True, blank=True)

    class Meta:
        db_table = 'payments'
        verbose_name = _('Payment')
        verbose_name_plural = _('Payments')
        ordering = ['-created_at']

    def __str__(self):
        return f"Payment for Order #{self.order.order_number} - {self.get_payment_method_display()}"

    @property
    def is_successful(self):
        """Check if payment is successful."""
        return self.status == 'completed'