import re
from django.test import TestCase
from django.urls import reverse
from .models import Product

class ProductAppTests(TestCase):
    """Test suite for the products app."""

    def setUp(self):
        """Set up initial data for tests."""
        self.valid_product_data = {
            'code': 'PROD-001',
            'name': 'Test Product A',
            'price': '99.99',
            'description': 'A beautiful test product.'
        }

    def test_product_model_fields(self):
        """Product._meta.get_fields() includes all expected fields with correct types and constraints."""
        field_map = {f.name: f for f in Product._meta.get_fields()}
        
        self.assertIn('id', field_map)
        self.assertIn('code', field_map)
        self.assertIn('name', field_map)
        self.assertIn('price', field_map)
        self.assertIn('description', field_map)
        self.assertIn('updated_at', field_map)

        code_field = field_map['code']
        self.assertTrue(code_field.unique)
        self.assertEqual(code_field.max_length, 32)
        
        name_field = field_map['name']
        self.assertEqual(name_field.max_length, 200)

    def test_product_list_view_renders_records(self):
        """GET /products/ returns 200, uses products/list.html, and displays products in a table."""
        prod1 = Product.objects.create(code='P-01', name='Widget X', price='12.50', description='First widget')
        prod2 = Product.objects.create(code='P-02', name='Gadget Y', price='45.00', description='Second gadget')
        
        response = self.client.get(reverse('products_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'products/list.html')
        
        content = response.content.decode('utf-8')
        # Check table headers/titles
        self.assertIn('Products', content)
        self.assertIn('Code', content)
        self.assertIn('Name', content)
        self.assertIn('Price', content)
        self.assertIn('Description', content)
        
        # Check database records and links
        self.assertIn('P-01', content)
        self.assertIn(reverse('products_edit', args=[prod1.id]), content)
        self.assertIn('Widget X', content)
        self.assertIn('$12.50', content)
        self.assertIn('First widget', content)
        
        self.assertIn('P-02', content)
        self.assertIn(reverse('products_edit', args=[prod2.id]), content)
        self.assertIn('Gadget Y', content)
        self.assertIn('$45.00', content)
        self.assertIn('Second gadget', content)
        
        # Check buttons
        self.assertContains(response, f'href="{reverse("products_create")}"')
        self.assertContains(response, 'title="Create new product"')
        self.assertContains(response, 'title="Close"')

    def test_product_list_no_thai_characters(self):
        """GET /products/ response contains no characters in Unicode range U+0E00-U+0E7F."""
        Product.objects.create(code='P-01', name='Widget X', price='12.50', description='First widget')
        response = self.client.get(reverse('products_list'))
        content = response.content.decode('utf-8')
        thai_pattern = re.compile(r'[\u0e00-\u0e7f]')
        self.assertIsNone(thai_pattern.search(content), "Thai characters found in products list page")

    def test_product_create_form_renders(self):
        """GET /products/new/ renders the form with fields and required labels."""
        response = self.client.get(reverse('products_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'products/form.html')
        
        content = response.content.decode('utf-8')
        # Check field inputs exist
        self.assertIn('name="code"', content)
        self.assertIn('name="name"', content)
        self.assertIn('name="price"', content)
        self.assertIn('name="description"', content)
        
        # Check required labels show red asterisks
        self.assertRegex(content, r'Code\s*<span class="text-danger">\*</span>')
        self.assertRegex(content, r'Name\s*<span class="text-danger">\*</span>')

    def test_product_create_valid_saves_and_redirects(self):
        """POST /products/new/ with valid data redirects to edit page and flashes message."""
        response = self.client.post(reverse('products_create'), data=self.valid_product_data, follow=True)
        self.assertEqual(Product.objects.count(), 1)
        product = Product.objects.first()
        self.assertRedirects(response, reverse('products_edit', args=[product.id]))
        self.assertContains(response, "Saving... Save successful")

    def test_product_create_invalid_re_renders(self):
        """POST /products/new/ with invalid data renders form with errors and doesn't save."""
        invalid_data = self.valid_product_data.copy()
        invalid_data['code'] = ''
        response = self.client.post(reverse('products_create'), data=invalid_data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Product.objects.count(), 0)
        self.assertContains(response, 'invalid-feedback')

    def test_product_edit_form_loads(self):
        """GET /products/<id>/edit/ loads form populated with the database record."""
        product = Product.objects.create(**self.valid_product_data)
        response = self.client.get(reverse('products_edit', args=[product.id]))
        self.assertEqual(response.status_code, 200)
        
        content = response.content.decode('utf-8')
        self.assertIn(f'value="{product.code}"', content)
        self.assertIn(f'value="{product.name}"', content)
        self.assertIn(product.description, content)

    def test_product_edit_save_persists(self):
        """POST /products/<id>/edit/ with modified name saves changes to database."""
        product = Product.objects.create(**self.valid_product_data)
        updated_data = self.valid_product_data.copy()
        updated_data['name'] = 'Updated Widget Name'
        
        response = self.client.post(reverse('products_edit', args=[product.id]), data=updated_data)
        self.assertRedirects(response, reverse('products_edit', args=[product.id]))
        
        product.refresh_from_db()
        self.assertEqual(product.name, 'Updated Widget Name')

    def test_product_delete_removes_record(self):
        """POST /products/<id>/delete/ deletes the product and redirects to list."""
        product = Product.objects.create(**self.valid_product_data)
        self.assertTrue(Product.objects.filter(pk=product.id).exists())
        
        response = self.client.post(reverse('products_delete', args=[product.id]))
        self.assertRedirects(response, reverse('products_list'))
        self.assertFalse(Product.objects.filter(pk=product.id).exists())

    def test_product_delete_get_returns_405(self):
        """GET /products/<id>/delete/ returns 405 method not allowed."""
        product = Product.objects.create(**self.valid_product_data)
        response = self.client.get(reverse('products_delete', args=[product.id]))
        self.assertEqual(response.status_code, 405)

    def test_product_form_has_close_button(self):
        """Product form has close button that routes to list view."""
        response = self.client.get(reverse('products_create'))
        self.assertContains(response, 'title="Close"')
        self.assertContains(response, f'href="{reverse("products_list")}"')

    def test_product_edit_form_has_delete_button(self):
        """Edit form has delete button, new form does not."""
        product = Product.objects.create(**self.valid_product_data)
        
        # Edit form has delete button
        response_edit = self.client.get(reverse('products_edit', args=[product.id]))
        self.assertContains(response_edit, 'data-action="delete"')
        
        # New form does not
        response_create = self.client.get(reverse('products_create'))
        self.assertNotContains(response_create, 'data-action="delete"')
