
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Review, ReviewImage, ReviewVote
from .serializers import (
    ReviewSerializer, ReviewCreateSerializer, ReviewImageSerializer, ReviewVoteSerializer
)
from apps.products.models import Product
from apps.orders.models import OrderItem


class ReviewCreateView(generics.CreateAPIView):
    """Review creation view"""
    serializer_class = ReviewCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        product_id = serializer.validated_data['product_id']
        product = get_object_or_404(Product, id=product_id)

        # Check if user has purchased this product
        has_purchased = OrderItem.objects.filter(
            order__user=self.request.user,
            product=product,
            order__status__in=['processing', 'shipped', 'delivered']
        ).exists()

        serializer.save(
            user=self.request.user,
            product=product,
            is_verified_purchase=has_purchased
        )


class ReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Review detail view"""
    queryset = Review.objects.all()

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return ReviewCreateSerializer
        return ReviewSerializer

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAuthenticated]
        return [permissions.AllowAny]

    def check_object_permissions(self, request, obj):
        if request.method in ['PUT', 'PATCH', 'DELETE']:
            if obj.user != request.user and not request.user.is_staff:
                self.permission_denied(
                    request, message="You don't have permission to edit this review"
                )
        return super().check_object_permissions(request, obj)


class ProductReviewsView(generics.ListAPIView):
    """Product reviews list view"""
    serializer_class = ReviewSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        product_id = self.kwargs['product_id']
        return Review.objects.filter(
            product_id=product_id,
            status='approved'
        ).select_related('user')


class ReviewImageListCreateView(generics.ListCreateAPIView):
    """Review images list and create view"""
    serializer_class = ReviewImageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        review_id = self.kwargs['review_id']
        return ReviewImage.objects.filter(review_id=review_id)

    def perform_create(self, serializer):
        review_id = self.kwargs['review_id']
        review = get_object_or_404(Review, id=review_id)

        # Check if user owns the review
        if review.user != self.request.user and not self.request.user.is_staff:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to add images to this review")

        serializer.save(review=review)


class ReviewImageDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Review image detail view"""
    queryset = ReviewImage.objects.all()
    serializer_class = ReviewImageSerializer

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAuthenticated]
        return [permissions.AllowAny]

    def check_object_permissions(self, request, obj):
        if request.method in ['PUT', 'PATCH', 'DELETE']:
            if obj.review.user != request.user and not request.user.is_staff:
                self.permission_denied(
                    request, message="You don't have permission to edit this image"
                )
        return super().check_object_permissions(request, obj)


class ReviewVoteView(generics.GenericAPIView):
    """Review vote view"""
    serializer_class = ReviewVoteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, review_id, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        vote_type = serializer.validated_data['vote_type']

        # Get review
        review = get_object_or_404(Review, id=review_id, status='approved')

        # Check if user already voted
        existing_vote = ReviewVote.objects.filter(
            review=review,
            user=request.user
        ).first()

        if existing_vote:
            # Update existing vote
            if existing_vote.vote_type == vote_type:
                # Same vote, remove it
                existing_vote.delete()
                return Response({'message': 'Vote removed'}, status=status.HTTP_200_OK)
            else:
                # Different vote, update it
                existing_vote.vote_type = vote_type
                existing_vote.save()
                return Response({'message': 'Vote updated'}, status=status.HTTP_200_OK)
        else:
            # Create new vote
            ReviewVote.objects.create(
                review=review,
                user=request.user,
                vote_type=vote_type
            )
            return Response({'message': 'Vote added'}, status=status.HTTP_201_CREATED)
