from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.views.decorators.http import require_POST

from customers.models import Customer
from products.models import Product
from .models import Invoice, InvoiceItem
from .forms import InvoiceForm, InvoiceItemFormSet

def invoice_list(request):
    """
    Renders the list of invoices.
    """
    invoices = Invoice.objects.all()
    return render(request, 'invoices/list.html', {'invoices': invoices})

def invoice_create(request):
    """
    Handles the creation of a new invoice with line items.
    """
    if request.method == 'POST':
        form = InvoiceForm(request.POST)
        formset = InvoiceItemFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                invoice = form.save(commit=False)
                # Temporarily save total_amount as 0.00
                invoice.total_amount = 0.00
                invoice.save()
                
                formset.instance = invoice
                formset.save()
                
                # Recalculate total_amount on server-side based on actual items saved
                total = sum(item.line_total for item in invoice.items.all())
                invoice.total_amount = total
                invoice.save()
                
            messages.success(request, "Saving... Save successful")
            return redirect('invoices_edit', id=invoice.id)
    else:
        form = InvoiceForm()
        formset = InvoiceItemFormSet()

    customers = Customer.objects.all()
    products = Product.objects.all()

    context = {
        'form': form,
        'formset': formset,
        'customers': customers,
        'products': products,
        'obj': None,
    }
    return render(request, 'invoices/form.html', context)

def invoice_edit(request, id):
    """
    Handles editing of an existing invoice with line items.
    """
    invoice = get_object_or_404(Invoice, pk=id)
    if request.method == 'POST':
        form = InvoiceForm(request.POST, instance=invoice)
        formset = InvoiceItemFormSet(request.POST, instance=invoice)
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                invoice = form.save()
                formset.save()
                
                # Recalculate total_amount on server-side based on remaining items
                total = sum(item.line_total for item in invoice.items.all())
                invoice.total_amount = total
                invoice.save()
                
            messages.success(request, "Saving... Save successful")
            return redirect('invoices_edit', id=invoice.id)
    else:
        form = InvoiceForm(instance=invoice)
        formset = InvoiceItemFormSet(instance=invoice)

    customers = Customer.objects.all()
    products = Product.objects.all()

    context = {
        'form': form,
        'formset': formset,
        'customers': customers,
        'products': products,
        'obj': invoice,
    }
    return render(request, 'invoices/form.html', context)

@require_POST
def invoice_delete(request, id):
    """
    Handles deletion of an invoice.
    """
    invoice = get_object_or_404(Invoice, pk=id)
    invoice.delete()
    return redirect('invoices_list')
