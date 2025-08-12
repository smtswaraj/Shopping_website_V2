from django.urls import path, include
from .views import get_product


urlpatterns = [
    path('<slug:slug>/', get_product, name='get_product'),
]