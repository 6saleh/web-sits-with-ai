
from rest_framework import serializers
from django.contrib.auth import get_user_model, authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, UserProfile, Address

User = get_user_model()


class UserRegisterSerializer(serializers.ModelSerializer):
    """User registration serializer"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'phone_number', 'password', 'password_confirm')

    def validate(self, attrs):
        # Check if passwords match
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")

        # Validate password strength
        validate_password(attrs['password'])

        return attrs

    def create(self, validated_data):
        # Remove password_confirm as it's not needed for user creation
        validated_data.pop('password_confirm', None)

        # Create user
        user = User.objects.create_user(**validated_data)
        return user


class UserLoginSerializer(serializers.Serializer):
    """User login serializer"""
    email = serializers.EmailField()
    password = serializers.CharField()

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            user = authenticate(username=email, password=password)

            if not user:
                raise serializers.ValidationError('Invalid credentials')

            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')

            attrs['user'] = user
            return attrs

        raise serializers.ValidationError('Must include email and password')


class UserSerializer(serializers.ModelSerializer):
    """User serializer"""
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'phone_number', 
                  'is_verified', 'date_joined', 'last_updated')
        read_only_fields = ('id', 'is_verified', 'date_joined', 'last_updated')


class UserProfileSerializer(serializers.ModelSerializer):
    """User profile serializer"""
    user = UserSerializer(read_only=True)

    class Meta:
        model = UserProfile
        fields = ('user', 'bio', 'avatar', 'gender', 'birth_date', 'website', 'language', 'timezone')

    def update(self, instance, validated_data):
        # Handle avatar upload
        avatar = validated_data.get('avatar')
        if avatar is None:
            # If avatar is set to empty, remove the current avatar
            if instance.avatar:
                instance.avatar.delete()
                instance.avatar = None

        return super().update(instance, validated_data)


class AddressSerializer(serializers.ModelSerializer):
    """Address serializer"""
    class Meta:
        model = Address
        fields = ('id', 'address_type', 'is_default', 'first_name', 'last_name', 
                  'company', 'address_line1', 'address_line2', 'city', 
                  'state_province', 'postal_code', 'country', 'phone')
        read_only_fields = ('id',)

    def validate(self, attrs):
        # Ensure that if this is set as default, we don't have another default of the same type
        is_default = attrs.get('is_default', False)
        address_type = attrs.get('address_type')

        if is_default and address_type:
            user = self.context['request'].user
            # Check if there's already a default address of this type
            existing_default = Address.objects.filter(
                user=user, 
                address_type=address_type, 
                is_default=True
            ).exists()

            if existing_default and (not self.instance or self.instance.address_type != address_type):
                # We'll handle this in the view to ensure atomicity
                pass

        return attrs


class PasswordChangeSerializer(serializers.Serializer):
    """Password change serializer"""
    old_password = serializers.CharField()
    new_password = serializers.CharField(min_length=8)
    new_password_confirm = serializers.CharField()

    def validate(self, attrs):
        # Check if new passwords match
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords don't match")

        # Validate new password strength
        validate_password(attrs['new_password'])

        return attrs


class PasswordResetSerializer(serializers.Serializer):
    """Password reset request serializer"""
    email = serializers.EmailField()

    def validate_email(self, value):
        # Check if user with this email exists
        if not User.objects.filter(email=value).exists():
            # Don't reveal that the user doesn't exist
            pass
        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Password reset confirmation serializer"""
    token = serializers.CharField()
    uid = serializers.CharField()
    new_password = serializers.CharField(min_length=8)
    new_password_confirm = serializers.CharField()

    def validate(self, attrs):
        # Check if new passwords match
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords don't match")

        # Validate new password strength
        validate_password(attrs['new_password'])

        return attrs
