
from rest_framework import serializers
from .models import Review, ReviewImage, ReviewVote


class ReviewSerializer(serializers.ModelSerializer):
    """Review serializer for API responses"""
    user_name = serializers.SerializerMethodField()
    user_avatar = serializers.SerializerMethodField()
    product_name = serializers.SerializerMethodField()
    product_slug = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    rating_stars = serializers.CharField(read_only=True)
    helpful_count = serializers.SerializerMethodField()
    not_helpful_count = serializers.SerializerMethodField()
    user_vote = serializers.SerializerMethodField()
    images = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = ('id', 'user', 'user_name', 'user_avatar', 'product', 'product_name', 
                  'product_slug', 'rating', 'rating_stars', 'title', 'comment', 'status', 
                  'status_display', 'is_verified_purchase', 'is_featured', 'admin_response', 
                  'admin_response_date', 'helpful_count', 'not_helpful_count', 'user_vote', 
                  'images', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'product', 'is_verified_purchase', 
                           'admin_response', 'admin_response_date', 'created_at', 'updated_at')

    def get_user_name(self, obj):
        """Get user's first name"""
        return obj.user.first_name

    def get_user_avatar(self, obj):
        """Get user's avatar URL"""
        if obj.user.profile.avatar:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.user.profile.avatar.url)
            return obj.user.profile.avatar.url
        return None

    def get_product_name(self, obj):
        """Get product name"""
        return obj.product.name

    def get_product_slug(self, obj):
        """Get product slug"""
        return obj.product.slug

    def get_helpful_count(self, obj):
        """Get count of helpful votes"""
        return obj.votes.filter(vote_type='helpful').count()

    def get_not_helpful_count(self, obj):
        """Get count of not helpful votes"""
        return obj.votes.filter(vote_type='not_helpful').count()

    def get_user_vote(self, obj):
        """Get current user's vote for this review"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            vote = obj.votes.filter(user=request.user).first()
            if vote:
                return vote.vote_type
        return None

    def get_images(self, obj):
        """Get review images"""
        images = obj.images.all()
        request = self.context.get('request')
        result = []

        for image in images:
            image_data = {
                'id': image.id,
                'caption': image.caption,
                'image': None
            }

            if image.image and request:
                image_data['image'] = request.build_absolute_uri(image.image.url)
            elif image.image:
                image_data['image'] = image.image.url

            result.append(image_data)

        return result


class ReviewCreateSerializer(serializers.ModelSerializer):
    """Review creation serializer"""
    product_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Review
        fields = ('product_id', 'rating', 'title', 'comment')

    def validate_product_id(self, value):
        """Validate that the product exists and is published"""
        from apps.products.models import Product
        try:
            product = Product.objects.get(id=value, status='published')
            return value
        except Product.DoesNotExist:
            raise serializers.ValidationError("Invalid product")

    def validate_rating(self, value):
        """Validate rating is between 1 and 5"""
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5")
        return value

    def validate(self, attrs):
        """Validate that the user hasn't already reviewed this product"""
        request = self.context.get('request')
        product_id = attrs['product_id']

        if Review.objects.filter(user=request.user, product_id=product_id).exists():
            raise serializers.ValidationError("You have already reviewed this product")

        return attrs


class ReviewImageSerializer(serializers.ModelSerializer):
    """Review image serializer"""
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ReviewImage
        fields = ('id', 'image', 'image_url', 'caption')
        read_only_fields = ('id',)

    def get_image_url(self, obj):
        """Get full URL for the image"""
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None


class ReviewVoteSerializer(serializers.Serializer):
    """Review vote serializer"""
    vote_type = serializers.ChoiceField(choices=ReviewVote.VOTE_CHOICES)
