
from django.db import models
from django.utils.translation import gettext_lazy as _


class Category(models.Model):
    """Product category model"""
    name = models.CharField(_('name'), max_length=100, unique=True)
    slug = models.SlugField(_('slug'), max_length=100, unique=True, help_text=_('URL-friendly version of the name'))
    description = models.TextField(_('description'), blank=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, blank=True, null=True, related_name='children')
    image = models.ImageField(_('image'), upload_to='categories/', blank=True, null=True)
    is_active = models.BooleanField(_('is active'), default=True)

    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Category')
        verbose_name_plural = _('Categories')
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_full_path(self):
        """Get the full category path including parent categories"""
        full_path = [self.name]
        parent = self.parent
        while parent:
            full_path.append(parent.name)
            parent = parent.parent
        return ' > '.join(reversed(full_path))


class Product(models.Model):
    """Main product model"""
    STATUS_CHOICES = [
        ('draft', _('Draft')),
        ('published', _('Published')),
        ('archived', _('Archived')),
    ]

    name = models.CharField(_('name'), max_length=200)
    slug = models.SlugField(_('slug'), max_length=200, unique=True, help_text=_('URL-friendly version of the name'))
    description = models.TextField(_('description'))
    short_description = models.CharField(_('short description'), max_length=255, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    status = models.CharField(_('status'), max_length=10, choices=STATUS_CHOICES, default='draft')

    # Pricing
    price = models.DecimalField(_('price'), max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(_('discount price'), max_digits=10, decimal_places=2, blank=True, null=True)

    # Stock
    stock_quantity = models.PositiveIntegerField(_('stock quantity'), default=0)
    in_stock = models.BooleanField(_('in stock'), default=True)

    # Metadata
    meta_title = models.CharField(_('meta title'), max_length=200, blank=True)
    meta_description = models.CharField(_('meta description'), max_length=255, blank=True)

    # Flags
    is_featured = models.BooleanField(_('is featured'), default=False)
    is_new = models.BooleanField(_('is new'), default=False)

    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Product')
        verbose_name_plural = _('Products')
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    @property
    def current_price(self):
        """Get the current price (discount price if available, otherwise regular price)"""
        return self.discount_price if self.discount_price else self.price

    @property
    def has_discount(self):
        """Check if product has a discount"""
        return self.discount_price is not None and self.discount_price < self.price

    @property
    def discount_percentage(self):
        """Calculate discount percentage"""
        if self.has_discount:
            return int((1 - self.discount_price / self.price) * 100)
        return 0


class ProductImage(models.Model):
    """Product images model"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(_('image'), upload_to='products/')
    alt_text = models.CharField(_('alt text'), max_length=255, blank=True)
    is_primary = models.BooleanField(_('is primary'), default=False)
    order = models.PositiveIntegerField(_('order'), default=0)

    created_at = models.DateTimeField(_('created at'), auto_now_add=True)

    class Meta:
        verbose_name = _('Product Image')
        verbose_name_plural = _('Product Images')
        ordering = ['order']

    def __str__(self):
        return f"{self.product.name} - Image {self.order}"

    def save(self, *args, **kwargs):
        # Ensure only one primary image per product
        if self.is_primary:
            ProductImage.objects.filter(
                product=self.product, 
                is_primary=True
            ).update(is_primary=False)
        super().save(*args, **kwargs)


class ProductVariant(models.Model):
    """Product variant model for size, color, etc."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    name = models.CharField(_('name'), max_length=100)
    sku = models.CharField(_('SKU'), max_length=100, unique=True)
    price = models.DecimalField(_('price'), max_digits=10, decimal_places=2, blank=True, null=True)
    discount_price = models.DecimalField(_('discount price'), max_digits=10, decimal_places=2, blank=True, null=True)
    stock_quantity = models.PositiveIntegerField(_('stock quantity'), default=0)
    in_stock = models.BooleanField(_('in stock'), default=True)

    # Variant attributes (can be extended with a separate model for more flexibility)
    color = models.CharField(_('color'), max_length=50, blank=True)
    size = models.CharField(_('size'), max_length=50, blank=True)
    material = models.CharField(_('material'), max_length=100, blank=True)

    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Product Variant')
        verbose_name_plural = _('Product Variants')
        unique_together = ('product', 'name')

    def __str__(self):
        return f"{self.product.name} - {self.name}"

    @property
    def current_price(self):
        """Get the current price (discount price if available, otherwise regular price)"""
        return self.discount_price if self.discount_price else (self.price if self.price else self.product.current_price)

    @property
    def has_discount(self):
        """Check if variant has a discount"""
        price = self.price if self.price else self.product.price
        discount_price = self.discount_price if self.discount_price else self.product.discount_price

        return discount_price is not None and discount_price < price


class Inventory(models.Model):
    """Inventory tracking model"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='inventory')
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, related_name='inventory', blank=True, null=True)
    quantity = models.PositiveIntegerField(_('quantity'), default=0)
    low_stock_threshold = models.PositiveIntegerField(_('low stock threshold'), default=10)
    last_restock_date = models.DateTimeField(_('last restock date'), blank=True, null=True)

    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Inventory')
        verbose_name_plural = _('Inventory')
        unique_together = ('product', 'variant')

    def __str__(self):
        if self.variant:
            return f"Inventory for {self.product.name} - {self.variant.name}"
        return f"Inventory for {self.product.name}"

    @property
    def is_low_stock(self):
        """Check if stock is below the threshold"""
        return self.quantity < self.low_stock_threshold
