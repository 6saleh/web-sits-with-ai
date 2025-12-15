from django.urls import path
from .views import RegisterView
from .views import CustomTokenObtainPairView
from .views import UpdateProfileView
from .views import ProfileView
from .views import ChangePasswordView


urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', CustomTokenObtainPairView.as_view(), name='custom_token_obtain_pair'),
    path('me/', ProfileView.as_view(), name='user-profile'),
    path('profile/update/', UpdateProfileView.as_view(), name='update-profile'),
    path('password/change/', ChangePasswordView.as_view(), name='change-password'),
]

