from django.shortcuts import render
from customers.models import Customer
from products.models import Product
from invoices.models import Invoice

def landing_view(request):
    """
    Renders the ERP Dashboard landing page.
    """
    customer_count = Customer.objects.count()
    product_count = Product.objects.count()
    invoice_count = Invoice.objects.count()

    context = {
        'customer_count': customer_count,
        'product_count': product_count,
        'invoice_count': invoice_count,
    }
    return render(request, "landing.html", context)