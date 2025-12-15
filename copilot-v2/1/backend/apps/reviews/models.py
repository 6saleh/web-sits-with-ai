
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MaxValueValidator, MinValueValidator
from apps.accounts.models import User
from apps.products.models import Product


class Review(models.Model):
    """Product review model"""
    RATING_CHOICES = [
        (1, _('1 star')),
        (2, _('2 stars')),
        (3, _('3 stars')),
        (4, _('4 stars')),
        (5, _('5 stars')),
    ]

    STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('approved', _('Approved')),
        ('rejected', _('Rejected')),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')

    rating = models.PositiveIntegerField(
        _('rating'), 
        choices=RATING_CHOICES, 
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    title = models.CharField(_('title'), max_length=255)
    comment = models.TextField(_('comment'))
    status = models.CharField(_('status'), max_length=10, choices=STATUS_CHOICES, default='pending')

    # Admin response
    admin_response = models.TextField(_('admin response'), blank=True)
    admin_response_date = models.DateTimeField(_('admin response date'), blank=True, null=True)

    # Flags
    is_verified_purchase = models.BooleanField(_('verified purchase'), default=False)
    is_featured = models.BooleanField(_('is featured'), default=False)

    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Review')
        verbose_name_plural = _('Reviews')
        unique_together = ('product', 'user')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email}'s review for {self.product.name} - {self.rating} stars"

    @property
    def rating_stars(self):
        """Get star representation of rating"""
        return "★" * self.rating + "☆" * (5 - self.rating)


class ReviewImage(models.Model):
    """Review image model"""
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(_('image'), upload_to='reviews/')
    caption = models.CharField(_('caption'), max_length=255, blank=True)

    created_at = models.DateTimeField(_('created at'), auto_now_add=True)

    class Meta:
        verbose_name = _('Review Image')
        verbose_name_plural = _('Review Images')

    def __str__(self):
        return f"Image for {self.review}"


class ReviewVote(models.Model):
    """Review vote model (helpful/not helpful)"""
    VOTE_CHOICES = [
        ('helpful', _('Helpful')),
        ('not_helpful', _('Not Helpful')),
    ]

    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    vote_type = models.CharField(_('vote type'), max_length=12, choices=VOTE_CHOICES)

    created_at = models.DateTimeField(_('created at'), auto_now_add=True)

    class Meta:
        verbose_name = _('Review Vote')
        verbose_name_plural = _('Review Votes')
        unique_together = ('review', 'user')

    def __str__(self):
        return f"{self.user.email} found {self.review} {self.get_vote_type_display()}"
