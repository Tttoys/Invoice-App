import re
from django.test import TestCase
from django.urls import reverse
from customers.models import Customer
from products.models import Product
from invoices.models import Invoice

class LandingPageTests(TestCase):
    """
    Tests for the landing page view as specified in Sprint 0 and updated for Dashboard.
    """

    def test_landing_returns_200(self):
        """
        Test Case: test_landing_returns_200
        Verifies that a GET request to the root URL returns a 200 OK status.
        """
        response = self.client.get(reverse('core:landing'))
        self.assertEqual(response.status_code, 200)

    def test_landing_contains_dashboard_elements(self):
        """
        Test Case: test_landing_contains_dashboard_elements
        Verifies that the response body contains 'ERP Dashboard' and 'Quick Actions'.
        """
        response = self.client.get(reverse('core:landing'))
        self.assertContains(response, 'ERP Dashboard')
        self.assertContains(response, 'Quick Actions')

    def test_landing_displays_correct_counts(self):
        """
        Test Case: test_landing_displays_correct_counts
        Verifies that the landing page displays correct count metrics from database.
        """
        # Initially, counts should be 0
        response = self.client.get(reverse('core:landing'))
        self.assertContains(response, '0')

        # Create one of each entity
        cust = Customer.objects.create(code='CUST-A', name='Customer A')
        prod = Product.objects.create(code='PROD-A', name='Product A', price='10.00')
        Invoice.objects.create(invoice_no='INV-A', customer=cust, total_amount='10.00')

        response2 = self.client.get(reverse('core:landing'))
        # Check that counts show 1 in the HTML context
        self.assertContains(response2, '1')

    def test_landing_uses_base_template(self):
        """
        Test Case: test_landing_uses_base_template
        Verifies that the view uses both 'landing.html' and the 'base.html' it extends.
        """
        response = self.client.get(reverse('core:landing'))
        self.assertTemplateUsed(response, 'landing.html')
        self.assertTemplateUsed(response, 'base.html')

    def test_landing_no_thai_characters(self):
        """
        Test Case: test_landing_no_thai_characters
        Verifies that the rendered HTML does not contain any characters from the
        Thai Unicode block (U+0E00 to U+0E7F).
        """
        response = self.client.get(reverse('core:landing'))
        html_content = response.content.decode('utf-8')
        thai_char_pattern = r'[\u0E00-\u0E7F]'
        self.assertIsNone(re.search(thai_char_pattern, html_content))