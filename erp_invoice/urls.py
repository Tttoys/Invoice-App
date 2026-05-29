from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),

    # Customer app
    path('customers/', include('customers.urls')),

    # Product and Invoice apps
    path('products/', include('products.urls')),
    path('invoices/', include('invoices.urls')),
]