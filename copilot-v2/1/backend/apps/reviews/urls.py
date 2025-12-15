
from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    # Review endpoints
    path('create/', views.ReviewCreateView.as_view(), name='review-create'),
    path('<int:pk>/', views.ReviewDetailView.as_view(), name='review-detail'),

    # Product reviews
    path('product/<int:product_id>/', views.ProductReviewsView.as_view(), name='product-reviews'),

    # Image endpoints
    path('<int:review_id>/images/', views.ReviewImageListCreateView.as_view(), name='review-images'),
    path('images/<int:image_pk>/', views.ReviewImageDetailView.as_view(), name='review-image-detail'),

    # Vote endpoints
    path('<int:review_id>/vote/', views.ReviewVoteView.as_view(), name='review-vote'),
]
