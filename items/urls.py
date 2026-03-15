"""
URL routing for Items CRUD API. All endpoints expect/return XML.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('items/', views.item_list),       # GET list
    path('items/create/', views.item_create),  # POST create
    path('items/<int:pk>/', views.item_detail),   # GET one
    path('items/<int:pk>/update/', views.item_update),  # PUT update
    path('items/<int:pk>/delete/', views.item_delete),  # DELETE
]
