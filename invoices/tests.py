import re
from django.test import TestCase
from django.urls import reverse
from customers.models import Customer
from products.models import Product
from .models import Invoice, InvoiceItem

class InvoiceAppTests(TestCase):
    """Test suite for the invoices app."""

    def setUp(self):
        """Set up initial data for tests."""
        self.customer = Customer.objects.create(
            code='CUST-001',
            name='Test Customer Inc.',
            email='test@customer.com'
        )
        self.product = Product.objects.create(
            code='PROD-001',
            name='Test Product A',
            price='100.00'
        )

    def test_invoice_model_fields(self):
        """Invoice._meta.get_fields() includes all expected fields with correct types and constraints."""
        field_map = {f.name: f for f in Invoice._meta.get_fields()}
        
        self.assertIn('id', field_map)
        self.assertIn('invoice_no', field_map)
        self.assertIn('customer', field_map)
        self.assertIn('date', field_map)
        self.assertIn('total_amount', field_map)
        self.assertIn('updated_at', field_map)

        invoice_no_field = field_map['invoice_no']
        self.assertTrue(invoice_no_field.unique)
        self.assertEqual(invoice_no_field.max_length, 32)
        
        customer_field = field_map['customer']
        self.assertEqual(customer_field.remote_field.model, Customer)

    def test_invoice_list_view_renders_records(self):
        """GET /invoices/ returns 200, uses invoices/list.html, and displays invoices in a table."""
        inv1 = Invoice.objects.create(invoice_no='INV-001', customer=self.customer, total_amount='1250.00')
        inv2 = Invoice.objects.create(invoice_no='INV-002', customer=self.customer, total_amount='340.50')
        
        response = self.client.get(reverse('invoices_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'invoices/list.html')
        
        content = response.content.decode('utf-8')
        # Check table headers/titles
        self.assertIn('Invoices', content)
        self.assertIn('Invoice No', content)
        self.assertIn('Customer', content)
        self.assertIn('Date', content)
        self.assertIn('Total Amount', content)
        
        # Check database records and links
        self.assertIn('INV-001', content)
        self.assertIn(reverse('invoices_edit', args=[inv1.id]), content)
        self.assertIn('CUST-001', content)
        self.assertIn('$1250.00', content)
        
        self.assertIn('INV-002', content)
        self.assertIn(reverse('invoices_edit', args=[inv2.id]), content)
        self.assertIn('$340.50', content)
        
        # Check buttons
        self.assertContains(response, f'href="{reverse("invoices_create")}"')
        self.assertContains(response, 'title="Create new invoice"')
        self.assertContains(response, 'title="Close"')

    def test_invoice_list_no_thai_characters(self):
        """GET /invoices/ response contains no characters in Unicode range U+0E00-U+0E7F."""
        Invoice.objects.create(invoice_no='INV-001', customer=self.customer, total_amount='1250.00')
        response = self.client.get(reverse('invoices_list'))
        content = response.content.decode('utf-8')
        thai_pattern = re.compile(r'[\u0e00-\u0e7f]')
        self.assertIsNone(thai_pattern.search(content), "Thai characters found in invoices list page")

    def test_invoice_create_form_renders(self):
        """GET /invoices/new/ renders the form and modals for Customer and Product LOVs."""
        response = self.client.get(reverse('invoices_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'invoices/form.html')
        
        content = response.content.decode('utf-8')
        self.assertIn('name="invoice_no"', content)
        self.assertIn('name="customer"', content)
        self.assertIn('items-TOTAL_FORMS', content)
        
        # Check modals and required asterisks
        self.assertIn('id="customerLovModal"', content)
        self.assertIn('id="productLovModal"', content)
        self.assertRegex(content, r'Invoice No\s*<span class="text-danger">\*</span>')
        self.assertRegex(content, r'Customer\s*<span class="text-danger">\*</span>')

    def test_invoice_create_valid_saves_and_redirects(self):
        """POST /invoices/new/ with valid header and line items saves successfully and redirects to edit."""
        post_data = {
            'invoice_no': 'INV-100',
            'customer': self.customer.id,
            'items-TOTAL_FORMS': '1',
            'items-INITIAL_FORMS': '0',
            'items-MIN_NUM_FORMS': '0',
            'items-MAX_NUM_FORMS': '1000',
            'items-0-product': self.product.id,
            'items-0-quantity': '5',
            'items-0-unit_price': '100.00',
            'items-0-line_total': '500.00',
        }
        response = self.client.post(reverse('invoices_create'), data=post_data, follow=True)
        self.assertEqual(Invoice.objects.count(), 1)
        self.assertEqual(InvoiceItem.objects.count(), 1)
        
        invoice = Invoice.objects.first()
        item = InvoiceItem.objects.first()
        
        self.assertEqual(invoice.invoice_no, 'INV-100')
        self.assertEqual(invoice.total_amount, 500.00)
        self.assertEqual(item.quantity, 5)
        
        self.assertRedirects(response, reverse('invoices_edit', args=[invoice.id]))
        self.assertContains(response, "Saving... Save successful")

    def test_invoice_edit_loads_populated_data(self):
        """GET /invoices/<id>/edit/ loads form pre-populated with header and line item data."""
        invoice = Invoice.objects.create(invoice_no='INV-200', customer=self.customer, total_amount='200.00')
        InvoiceItem.objects.create(invoice=invoice, product=self.product, quantity=2, unit_price='100.00', line_total='200.00')
        
        response = self.client.get(reverse('invoices_edit', args=[invoice.id]))
        self.assertEqual(response.status_code, 200)
        
        content = response.content.decode('utf-8')
        self.assertIn('value="INV-200"', content)
        self.assertIn(f'value="{self.customer.id}"', content)
        self.assertIn('value="2"', content)
        self.assertIn('value="100.00"', content)

    def test_invoice_edit_save_persists_changes(self):
        """POST /invoices/<id>/edit/ saves updated line items and recalculates totals."""
        invoice = Invoice.objects.create(invoice_no='INV-200', customer=self.customer, total_amount='200.00')
        item = InvoiceItem.objects.create(invoice=invoice, product=self.product, quantity=2, unit_price='100.00', line_total='200.00')
        
        post_data = {
            'invoice_no': 'INV-200-REV',
            'customer': self.customer.id,
            'items-TOTAL_FORMS': '1',
            'items-INITIAL_FORMS': '1',
            'items-MIN_NUM_FORMS': '0',
            'items-MAX_NUM_FORMS': '1000',
            'items-0-id': item.id,
            'items-0-product': self.product.id,
            'items-0-quantity': '10',  # Modified quantity
            'items-0-unit_price': '100.00',
            'items-0-line_total': '1000.00',
        }
        response = self.client.post(reverse('invoices_edit', args=[invoice.id]), data=post_data, follow=True)
        self.assertRedirects(response, reverse('invoices_edit', args=[invoice.id]))
        
        invoice.refresh_from_db()
        item.refresh_from_db()
        self.assertEqual(invoice.invoice_no, 'INV-200-REV')
        self.assertEqual(invoice.total_amount, 1000.00)
        self.assertEqual(item.quantity, 10)

    def test_invoice_delete_removes_record_and_cascades(self):
        """POST /invoices/<id>/delete/ deletes the invoice and its line items."""
        invoice = Invoice.objects.create(invoice_no='INV-300', customer=self.customer, total_amount='100.00')
        InvoiceItem.objects.create(invoice=invoice, product=self.product, quantity=1, unit_price='100.00', line_total='100.00')
        
        self.assertTrue(Invoice.objects.filter(pk=invoice.id).exists())
        self.assertTrue(InvoiceItem.objects.filter(invoice_id=invoice.id).exists())
        
        response = self.client.post(reverse('invoices_delete', args=[invoice.id]))
        self.assertRedirects(response, reverse('invoices_list'))
        
        self.assertFalse(Invoice.objects.filter(pk=invoice.id).exists())
        self.assertFalse(InvoiceItem.objects.filter(invoice_id=invoice.id).exists())

    def test_invoice_delete_get_returns_405(self):
        """GET /invoices/<id>/delete/ is rejected with 405 Method Not Allowed."""
        invoice = Invoice.objects.create(invoice_no='INV-300', customer=self.customer, total_amount='100.00')
        response = self.client.get(reverse('invoices_delete', args=[invoice.id]))
        self.assertEqual(response.status_code, 405)
