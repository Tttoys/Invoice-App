from django.urls import path
from . import views

urlpatterns = [
    path('', views.product_list, name='products_list'),
    path('new/', views.product_create, name='products_create'),
    path('<int:id>/edit/', views.product_edit, name='products_edit'),
    path('<int:id>/delete/', views.product_delete, name='products_delete'),
]
