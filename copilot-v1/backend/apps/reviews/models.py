"""
Review and rating models for the e-commerce platform.
"""

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _


class Review(models.Model):
    """
    Product review model.
    """
    RATING_CHOICES = [
        (1, _('1 Star - Poor')),
        (2, _('2 Stars - Fair')),
        (3, _('3 Stars - Good')),
        (4, _('4 Stars - Very Good')),
        (5, _('5 Stars - Excellent')),
    ]

    # Review details
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    order = models.ForeignKey(
        'orders.Order',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviews',
        help_text=_('Order this review is associated with (for verified purchases)')
    )
    
    # Review content
    title = models.CharField(
        _('review title'),
        max_length=200,
        help_text=_('Brief summary of your review')
    )
    content = models.TextField(
        _('review content'),
        help_text=_('Detailed review of the product')
    )
    rating = models.PositiveIntegerField(
        _('rating'),
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    
    # Review metadata
    is_verified_purchase = models.BooleanField(
        _('verified purchase'),
        default=False,
        help_text=_('Review from a customer who purchased this product')
    )
    is_approved = models.BooleanField(
        _('approved'),
        default=True,
        help_text=_('Review is approved and visible to customers')
    )
    is_featured = models.BooleanField(
        _('featured review'),
        default=False,
        help_text=_('Highlight this review')
    )
    
    # Helpfulness tracking
    helpful_count = models.PositiveIntegerField(
        _('helpful votes'),
        default=0
    )
    not_helpful_count = models.PositiveIntegerField(
        _('not helpful votes'),
        default=0
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    approved_at = models.DateTimeField(_('approved at'), null=True, blank=True)

    class Meta:
        db_table = 'reviews'
        verbose_name = _('Review')
        verbose_name_plural = _('Reviews')
        ordering = ['-created_at']
        unique_together = ['product', 'user']  # One review per product per user
        indexes = [
            models.Index(fields=['product', 'is_approved']),
            models.Index(fields=['user']),
            models.Index(fields=['rating']),
            models.Index(fields=['is_verified_purchase']),
        ]

    def __str__(self):
        return f"{self.title} by {self.user.get_full_name()} ({self.rating} stars)"

    def save(self, *args, **kwargs):
        # Set verified purchase flag if order exists
        if self.order and not self.is_verified_purchase:
            # Check if the order contains this product and is completed
            if (self.order.items.filter(product=self.product).exists() and 
                self.order.status in ['delivered', 'completed']):
                self.is_verified_purchase = True
                
        super().save(*args, **kwargs)

    @property
    def helpfulness_ratio(self):
        """Calculate the helpfulness ratio (helpful / total votes)."""
        total_votes = self.helpful_count + self.not_helpful_count
        if total_votes == 0:
            return 0
        return (self.helpful_count / total_votes) * 100

    @property
    def is_recent(self):
        """Check if review is recent (within last 30 days)."""
        from django.utils import timezone
        from datetime import timedelta
        return self.created_at >= timezone.now() - timedelta(days=30)


class ReviewImage(models.Model):
    """
    Images attached to product reviews.
    """
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='images'
    )
    image = models.ImageField(
        _('review image'),
        upload_to='reviews/images/'
    )
    caption = models.CharField(
        _('image caption'),
        max_length=200,
        blank=True
    )
    sort_order = models.PositiveIntegerField(
        _('sort order'),
        default=0
    )
    
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)

    class Meta:
        db_table = 'review_images'
        verbose_name = _('Review Image')
        verbose_name_plural = _('Review Images')
        ordering = ['sort_order', 'created_at']

    def __str__(self):
        return f"Image for review: {self.review.title}"


class ReviewHelpfulness(models.Model):
    """
    Track user votes on review helpfulness.
    """
    VOTE_CHOICES = [
        ('helpful', _('Helpful')),
        ('not_helpful', _('Not Helpful')),
    ]

    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='helpfulness_votes'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    vote = models.CharField(
        _('vote'),
        max_length=20,
        choices=VOTE_CHOICES
    )
    
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        db_table = 'review_helpfulness'
        verbose_name = _('Review Helpfulness Vote')
        verbose_name_plural = _('Review Helpfulness Votes')
        unique_together = ['review', 'user']  # One vote per review per user

    def __str__(self):
        return f"{self.user.get_full_name()} voted '{self.vote}' on review: {self.review.title}"

    def save(self, *args, **kwargs):
        # Update review helpfulness counts
        is_new = self.pk is None
        old_vote = None
        
        if not is_new:
            old_vote = ReviewHelpfulness.objects.get(pk=self.pk).vote
        
        super().save(*args, **kwargs)
        
        # Update the review's helpfulness counts
        if is_new:
            if self.vote == 'helpful':
                self.review.helpful_count += 1
            else:
                self.review.not_helpful_count += 1
        elif old_vote != self.vote:
            # Vote changed
            if old_vote == 'helpful':
                self.review.helpful_count -= 1
                self.review.not_helpful_count += 1
            else:
                self.review.helpful_count += 1
                self.review.not_helpful_count -= 1
        
        self.review.save()

    def delete(self, *args, **kwargs):
        # Update review helpfulness counts when vote is deleted
        if self.vote == 'helpful':
            self.review.helpful_count -= 1
        else:
            self.review.not_helpful_count -= 1
        
        self.review.save()
        super().delete(*args, **kwargs)