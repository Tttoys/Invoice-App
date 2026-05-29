from django.db import models

class Invoice(models.Model):
    """
    Represents an invoice entity.
    """
    invoice_no = models.CharField(max_length=32, unique=True)
    customer = models.ForeignKey('customers.Customer', on_delete=models.PROTECT)
    date = models.DateField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-invoice_no"]

    def __str__(self):
        return self.invoice_no

class InvoiceItem(models.Model):
    """
    Represents a line item in an invoice.
    """
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('products.Product', on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    line_total = models.DecimalField(max_digits=10, decimal_places=2)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.invoice.invoice_no} - {self.product.code}"
