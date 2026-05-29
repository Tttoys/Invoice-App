from django import forms
from .models import Product

class ProductForm(forms.ModelForm):
    """
    ModelForm for the Product model.
    """
    class Meta:
        model = Product
        fields = [
            'code',
            'name',
            'price',
            'description',
        ]
        widgets = {
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control text-end', 'step': '0.01'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
