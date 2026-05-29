from django import forms
from django.forms import inlineformset_factory
from .models import Invoice, InvoiceItem

class InvoiceForm(forms.ModelForm):
    """
    ModelForm for the Invoice model.
    """
    class Meta:
        model = Invoice
        fields = ['invoice_no', 'customer']
        widgets = {
            'invoice_no': forms.TextInput(attrs={'class': 'form-control'}),
            'customer': forms.HiddenInput(),
        }

class InvoiceItemForm(forms.ModelForm):
    """
    ModelForm for the InvoiceItem model.
    """
    class Meta:
        model = InvoiceItem
        fields = ['product', 'quantity', 'unit_price', 'line_total']
        widgets = {
            'product': forms.HiddenInput(),
            'quantity': forms.NumberInput(attrs={'class': 'form-control text-end quantity-field', 'min': '1'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control text-end price-field', 'step': '0.01'}),
            'line_total': forms.NumberInput(attrs={'class': 'form-control text-end total-field', 'readonly': 'readonly', 'step': '0.01'}),
        }

InvoiceItemFormSet = inlineformset_factory(
    Invoice,
    InvoiceItem,
    form=InvoiceItemForm,
    fields=['product', 'quantity', 'unit_price', 'line_total'],
    extra=1,
    can_delete=True
)
