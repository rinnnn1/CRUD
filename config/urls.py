"""
URL configuration for CRUD XML API.
"""
from django.urls import path, include

urlpatterns = [
    path('api/', include('items.urls')),
]
