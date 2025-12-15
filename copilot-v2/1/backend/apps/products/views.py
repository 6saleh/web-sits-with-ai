
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import Category, Product, ProductImage, ProductVariant
from .serializers import (
    CategorySerializer, ProductSerializer, ProductDetailSerializer,
    ProductImageSerializer, ProductVariantSerializer
)
from apps.reviews.serializers import ReviewSerializer


class CategoryListCreateView(generics.ListCreateAPIView):
    """Category list and create view"""
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny]


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Category detail view"""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny]


class CategoryProductsView(generics.ListAPIView):
    """Products in a specific category view"""
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        category_id = self.kwargs['pk']
        return Product.objects.filter(
            category_id=category_id, 
            status='published'
        ).select_related('category').prefetch_related('images', 'variants')


class ProductListCreateView(generics.ListCreateAPIView):
    """Product list and create view"""
    serializer_class = ProductSerializer

    def get_queryset(self):
        queryset = Product.objects.filter(status='published').select_related('category').prefetch_related('images', 'variants')

        # Filter by category if provided
        category_id = self.request.query_params.get('category')
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        # Filter by price range if provided
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        if min_price:
            queryset = queryset.filter(current_price__gte=min_price)
        if max_price:
            queryset = queryset.filter(current_price__lte=max_price)

        # Sort by
        sort_by = self.request.query_params.get('sort_by', 'created_at')
        if sort_by == 'price_low':
            queryset = queryset.order_by('current_price')
        elif sort_by == 'price_high':
            queryset = queryset.order_by('-current_price')
        elif sort_by == 'name':
            queryset = queryset.order_by('name')
        elif sort_by == 'newest':
            queryset = queryset.order_by('-created_at')
        else:
            queryset = queryset.order_by('-created_at')

        return queryset

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny]


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Product detail view"""
    queryset = Product.objects.all().select_related('category').prefetch_related('images', 'variants')

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return ProductDetailSerializer
        return ProductSerializer

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny]


class ProductVariantsView(generics.ListAPIView):
    """Product variants view"""
    serializer_class = ProductVariantSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        product_id = self.kwargs['pk']
        return ProductVariant.objects.filter(product_id=product_id)


class ProductReviewsView(generics.ListAPIView):
    """Product reviews view"""
    serializer_class = ReviewSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        from apps.reviews.models import Review
        product_id = self.kwargs['pk']
        return Review.objects.filter(
            product_id=product_id, 
            status='approved'
        ).select_related('user')


class ProductImageListCreateView(generics.ListCreateAPIView):
    """Product images list and create view"""
    serializer_class = ProductImageSerializer

    def get_queryset(self):
        product_id = self.kwargs['pk']
        return ProductImage.objects.filter(product_id=product_id).order_by('order')

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny]

    def perform_create(self, serializer):
        product_id = self.kwargs['pk']
        product = get_object_or_404(Product, id=product_id)
        serializer.save(product=product)


class ProductImageDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Product image detail view"""
    queryset = ProductImage.objects.all()
    serializer_class = ProductImageSerializer

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny]


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def ProductSearchView(request):
    """Product search view"""
    query = request.query_params.get('q', '')
    category_id = request.query_params.get('category')
    min_price = request.query_params.get('min_price')
    max_price = request.query_params.get('max_price')

    products = Product.objects.filter(status='published')

    if query:
        products = products.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query) | 
            Q(short_description__icontains=query)
        )

    if category_id:
        products = products.filter(category_id=category_id)

    if min_price:
        products = products.filter(current_price__gte=min_price)

    if max_price:
        products = products.filter(current_price__lte=max_price)

    products = products.select_related('category').prefetch_related('images', 'variants')

    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def ProductFeaturedView(request):
    """Featured products view"""
    products = Product.objects.filter(
        status='published', 
        is_featured=True
    ).select_related('category').prefetch_related('images', 'variants')

    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)
