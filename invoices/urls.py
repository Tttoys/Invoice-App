from django.urls import path
from . import views

urlpatterns = [
    path('', views.invoice_list, name='invoices_list'),
    path('new/', views.invoice_create, name='invoices_create'),
    path('<int:id>/edit/', views.invoice_edit, name='invoices_edit'),
    path('<int:id>/delete/', views.invoice_delete, name='invoices_delete'),
]
