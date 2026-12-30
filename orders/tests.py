from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from books.models import Book

from .models import Order, OrderItem


class CheckoutTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title="A Quiet Chapter",
            author="A. Reader",
            price=Decimal("12.50"),
            stock=2,
        )
        self.client.post(reverse("cart:add", args=[self.book.pk]))

    def test_checkout_creates_order_and_confirmation(self):
        response = self.client.post(
            reverse("orders:checkout"),
            {
                "full_name": "Reader Example",
                "email": "reader@example.com",
                "phone": "+233 555 010 020",
                "delivery_address": "12 Book Lane, Accra",
            },
        )

        order = Order.objects.get(email="reader@example.com")
        self.assertRedirects(
            response,
            reverse("orders:confirmation", kwargs={"reference": order.reference}),
        )
        self.assertEqual(order.subtotal, Decimal("12.50"))
        self.assertEqual(OrderItem.objects.filter(order=order).count(), 1)
        self.assertEqual(self.client.session.get("cart"), {})

        confirmation = self.client.get(response.url)
        self.assertContains(confirmation, "Reader Example")
        self.assertContains(confirmation, "A Quiet Chapter")
        self.assertContains(
            confirmation,
            'name="google-site-verification" content="p66Wkvafs_rQHexUFpqxxk2sl60MA_oZBxXqFB52_L4"',
        )

    def test_checkout_requires_customer_details(self):
        response = self.client.post(reverse("orders:checkout"), {"email": "not-an-email"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)
        self.assertContains(response, "This field is required.")