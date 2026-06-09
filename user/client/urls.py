from django.urls import path
from .views import register_callback, make_change, webhook

urlpatterns = [
    path('api/register_callback/', register_callback, name='register_callback'),
    path('api/make_change/', make_change, name='make_change'),
    path('webhook/', webhook, name='webhook'),
]
