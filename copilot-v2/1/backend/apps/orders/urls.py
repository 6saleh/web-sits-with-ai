
from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    # Cart endpoints
    path('cart/', views.CartDetailView.as_view(), name='cart-detail'),
    path('cart/add/', views.CartAddItemView.as_view(), name='cart-add-item'),
    path('cart/update/', views.CartUpdateItemView.as_view(), name='cart-update-item'),
    path('cart/remove/', views.CartRemoveItemView.as_view(), name='cart-remove-item'),
    path('cart/clear/', views.CartClearView.as_view(), name='cart-clear'),

    # Order endpoints
    path('', views.OrderListCreateView.as_view(), name='order-list'),
    path('<int:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
    path('<int:pk>/cancel/', views.OrderCancelView.as_view(), name='order-cancel'),

    # Payment endpoints
    path('payment/', views.PaymentView.as_view(), name='payment'),
    path('payment/success/', views.PaymentSuccessView.as_view(), name='payment-success'),
    path('payment/cancel/', views.PaymentCancelView.as_view(), name='payment-cancel'),
]
