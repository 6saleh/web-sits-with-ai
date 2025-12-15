
from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    # Category endpoints
    path('categories/', views.CategoryListCreateView.as_view(), name='category-list'),
    path('categories/<int:pk>/', views.CategoryDetailView.as_view(), name='category-detail'),
    path('categories/<int:pk>/products/', views.CategoryProductsView.as_view(), name='category-products'),

    # Product endpoints
    path('', views.ProductListCreateView.as_view(), name='product-list'),
    path('<int:pk>/', views.ProductDetailView.as_view(), name='product-detail'),
    path('<int:pk>/variants/', views.ProductVariantsView.as_view(), name='product-variants'),
    path('<int:pk>/reviews/', views.ProductReviewsView.as_view(), name='product-reviews'),

    # Product image endpoints
    path('<int:pk>/images/', views.ProductImageListCreateView.as_view(), name='product-images'),
    path('images/<int:image_pk>/', views.ProductImageDetailView.as_view(), name='product-image-detail'),

    # Search and filter endpoints
    path('search/', views.ProductSearchView.as_view(), name='product-search'),
    path('featured/', views.ProductFeaturedView.as_view(), name='product-featured'),
]
