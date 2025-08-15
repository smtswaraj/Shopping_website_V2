
from django.urls import path
from accounts.views import login_page, register_page, activate_email, cart, remove_coupon, success

urlpatterns = [
    path('login/', login_page, name='login_page'),
    path('register/' , register_page , name="register"),
    path('activate/<str:email_token>/', activate_email, name='activate_email'),
    path('cart/', cart, name='cart'),  # Assuming you have a cart view
    path('remove_coupon/<cart_id>/', remove_coupon, name='remove_coupon'),  # Assuming you have a remove coupon view
    path('success/', success, name='payment_success'),  # Add success view for payment
]