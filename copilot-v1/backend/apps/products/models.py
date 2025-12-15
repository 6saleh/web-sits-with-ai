"""
Product-related models for the e-commerce platform.
"""

from django.db import models
from django.core.validators import MinValueValidator
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from django.urls import reverse
import uuid


class Category(models.Model):
    """
    Product category model with hierarchical structure.
    """
    name = models.CharField(_('category name'), max_length=200, unique=True)
    slug = models.SlugField(_('slug'), max_length=200, unique=True)
    description = models.TextField(_('description'), blank=True)
    image = models.ImageField(
        _('category image'), 
        upload_to='categories/', 
        null=True, 
        blank=True
    )
    
    # Hierarchical structure
    parent = models.ForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        related_name='children',
        null=True, 
        blank=True,
        verbose_name=_('parent category')
    )
    
    # Status and ordering
    is_active = models.BooleanField(_('active'), default=True)
    sort_order = models.PositiveIntegerField(_('sort order'), default=0)
    
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        db_table = 'categories'
        verbose_name = _('Category')
        verbose_name_plural = _('Categories')
        ordering = ['sort_order', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Product(models.Model):
    """
    Main product model.
    """
    PRODUCT_STATUS_CHOICES = [
        ('draft', _('Draft')),
        ('active', _('Active')),
        ('inactive', _('Inactive')),
    ]

    # Basic information
    name = models.CharField(_('product name'), max_length=200)
    slug = models.SlugField(_('slug'), max_length=200, unique=True)
    description = models.TextField(_('description'))
    short_description = models.TextField(
        _('short description'), 
        max_length=500, 
        blank=True
    )
    
    # Product identification
    sku = models.CharField(
        _('SKU'), 
        max_length=100, 
        unique=True,
        help_text=_('Stock Keeping Unit - unique product identifier')
    )
    
    # Categorization
    category = models.ForeignKey(
        Category, 
        on_delete=models.PROTECT, 
        related_name='products',
        verbose_name=_('primary category')
    )
    
    # Pricing
    price = models.DecimalField(
        _('price'), 
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    compare_price = models.DecimalField(
        _('compare at price'), 
        max_digits=10, 
        decimal_places=2,
        null=True, 
        blank=True,
        validators=[MinValueValidator(0)],
        help_text=_('Original price before discount')
    )
    
    # Inventory
    quantity = models.PositiveIntegerField(_('quantity'), default=0)
    track_inventory = models.BooleanField(_('track inventory'), default=True)
    
    # Status and visibility
    status = models.CharField(
        _('status'), 
        max_length=20, 
        choices=PRODUCT_STATUS_CHOICES,
        default='draft'
    )
    is_featured = models.BooleanField(_('featured product'), default=False)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        db_table = 'products'
        verbose_name = _('Product')
        verbose_name_plural = _('Products')
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        
        if not self.sku:
            # Generate SKU if not provided
            self.sku = f"PRD-{uuid.uuid4().hex[:8].upper()}"
            
        super().save(*args, **kwargs)

    @property
    def is_on_sale(self):
        """Check if product is on sale."""
        return self.compare_price and self.compare_price > self.price

    @property
    def is_in_stock(self):
        """Check if product is in stock."""
        if not self.track_inventory:
            return True
        return self.quantity > 0


class ProductImage(models.Model):
    """
    Product image model for multiple images per product.
    """
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name='images'
    )
    image = models.ImageField(
        _('image'), 
        upload_to='products/images/'
    )
    alt_text = models.CharField(
        _('alternative text'), 
        max_length=200,
        help_text=_('Descriptive text for accessibility and SEO')
    )
    is_primary = models.BooleanField(
        _('primary image'), 
        default=False
    )
    sort_order = models.PositiveIntegerField(_('sort order'), default=0)
    
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)

    class Meta:
        db_table = 'product_images'
        verbose_name = _('Product Image')
        verbose_name_plural = _('Product Images')
        ordering = ['sort_order', 'created_at']

    def __str__(self):
        return f"Image for {self.product.name}"

    def save(self, *args, **kwargs):
        # Ensure only one primary image per product
        if self.is_primary:
            ProductImage.objects.filter(
                product=self.product, 
                is_primary=True
            ).exclude(pk=self.pk).update(is_primary=False)
        super().save(*args, **kwargs)