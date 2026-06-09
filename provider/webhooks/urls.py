from django.urls import path
from .views import receive, register_client, trigger_change

urlpatterns = [
    path('', receive, name='receive'),
    path('register/', register_client, name='register_client'),
    path('trigger/', trigger_change, name='trigger_change'),
]
