from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST

from .models import Product
from .forms import ProductForm

def product_list(request):
    """
    Renders the list of products.
    """
    products = Product.objects.all()
    return render(request, 'products/list.html', {'products': products})

def product_create(request):
    """
    Handles creation of a new product.
    """
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            obj = form.save()
            messages.success(request, "Saving... Save successful")
            return redirect('products_edit', id=obj.id)
    else:
        form = ProductForm()

    context = {
        'form': form,
        'obj': None,
    }
    return render(request, 'products/form.html', context)

def product_edit(request, id):
    """
    Handles editing an existing product.
    """
    product = get_object_or_404(Product, pk=id)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            obj = form.save()
            messages.success(request, "Saving... Save successful")
            return redirect('products_edit', id=obj.id)
    else:
        form = ProductForm(instance=product)

    context = {
        'form': form,
        'obj': product,
    }
    return render(request, 'products/form.html', context)

@require_POST
def product_delete(request, id):
    """
    Handles deletion of a product.
    """
    product = get_object_or_404(Product, pk=id)
    product.delete()
    return redirect('products_list')
