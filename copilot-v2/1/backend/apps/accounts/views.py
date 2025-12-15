
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate, get_user_model
from django.shortcuts import get_object_or_404
from .serializers import (
    UserRegisterSerializer, UserLoginSerializer, UserSerializer, 
    UserProfileSerializer, AddressSerializer, PasswordChangeSerializer,
    PasswordResetSerializer, PasswordResetConfirmSerializer
)
from .models import User, UserProfile, Address

User = get_user_model()


class UserRegisterView(generics.CreateAPIView):
    """User registration view"""
    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Create user profile
        UserProfile.objects.create(user=user)

        # Create token
        token, created = Token.objects.get_or_create(user=user)

        return Response({
            'user': UserSerializer(user).data,
            'token': token.key
        }, status=status.HTTP_201_CREATED)


class UserLoginView(generics.GenericAPIView):
    """User login view"""
    serializer_class = UserLoginSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        user = authenticate(request, email=email, password=password)

        if user:
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                'user': UserSerializer(user).data,
                'token': token.key
            })
        else:
            return Response(
                {'error': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED
            )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def UserLogoutView(request):
    """User logout view"""
    try:
        # Delete the token to force logout
        request.user.auth_token.delete()
        return Response({'message': 'Successfully logged out'}, 
                        status=status.HTTP_200_OK)
    except:
        return Response({'error': 'Error logging out'}, 
                        status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(generics.RetrieveAPIView):
    """User profile view"""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserProfileUpdateView(generics.UpdateAPIView):
    """User profile update view"""
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile


class AddressListCreateView(generics.ListCreateAPIView):
    """Address list and create view"""
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Address detail view"""
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)


class DefaultAddressView(generics.GenericAPIView):
    """Default address view"""
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, address_type, *args, **kwargs):
        """Set default address for shipping or billing"""
        address_id = request.data.get('address_id')

        if not address_id:
            return Response(
                {'error': 'Address ID is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        address = get_object_or_404(
            Address, 
            id=address_id, 
            user=request.user,
            address_type=address_type
        )

        # Set this address as default and unset others
        Address.objects.filter(
            user=request.user, 
            address_type=address_type
        ).update(is_default=False)

        address.is_default = True
        address.save()

        return Response({
            'message': f'Default {address_type} address updated successfully',
            'address': AddressSerializer(address).data
        })


class PasswordChangeView(generics.GenericAPIView):
    """Password change view"""
    serializer_class = PasswordChangeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        old_password = serializer.validated_data['old_password']
        new_password = serializer.validated_data['new_password']

        if not user.check_password(old_password):
            return Response(
                {'error': 'Invalid old password'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(new_password)
        user.save()

        # Update token (invalidates all other tokens)
        Token.objects.filter(user=user).delete()
        token = Token.objects.create(user=user)

        return Response({
            'message': 'Password changed successfully',
            'token': token.key
        })


class PasswordResetView(generics.GenericAPIView):
    """Password reset request view"""
    serializer_class = PasswordResetSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']

        try:
            user = User.objects.get(email=email)
            # In a real application, you would send a password reset email here
            # For now, we'll just return a success message
            return Response({
                'message': 'Password reset email sent if account exists'
            })
        except User.DoesNotExist:
            # Don't reveal that the user doesn't exist
            return Response({
                'message': 'Password reset email sent if account exists'
            })


class PasswordResetConfirmView(generics.GenericAPIView):
    """Password reset confirmation view"""
    serializer_class = PasswordResetConfirmSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # In a real application, you would validate the token and reset the password
        # For now, we'll just return a success message
        return Response({
            'message': 'Password has been reset successfully'
        })
