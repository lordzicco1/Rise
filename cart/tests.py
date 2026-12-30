from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from books.models import Book


class ShoppingCartTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title="A Quiet Chapter",
            author="A. Reader",
            price=Decimal("12.50"),
            stock=2,
        )

    def test_add_to_cart_and_limit_quantity_to_stock(self):
        add_url = reverse("cart:add", args=[self.book.pk])

        for _ in range(3):
            response = self.client.post(add_url)

        self.assertRedirects(response, reverse("cart:detail"))
        self.assertEqual(self.client.session["cart"][str(self.book.pk)], 2)

    def test_cart_displays_subtotal_and_can_remove_a_book(self):
        self.client.post(reverse("cart:add", args=[self.book.pk]))
        response = self.client.get(reverse("cart:detail"))

        self.assertContains(response, "A Quiet Chapter")
        self.assertContains(response, "12.50")

        response = self.client.post(reverse("cart:remove", args=[self.book.pk]))

        self.assertRedirects(response, reverse("cart:detail"))
        self.assertNotIn(str(self.book.pk), self.client.session.get("cart", {}))

    def test_out_of_stock_book_cannot_be_added(self):
        self.book.stock = 0
        self.book.save()

        self.client.post(reverse("cart:add", args=[self.book.pk]))

        self.assertNotIn(str(self.book.pk), self.client.session.get("cart", {}))

    def test_quantity_update_cannot_exceed_available_stock(self):
        session = self.client.session
        session["cart"] = {str(self.book.pk): 1}
        session.save()

        self.client.post(
            reverse("cart:update", args=[self.book.pk]),
            {"quantity": 99},
        )

        self.assertEqual(self.client.session["cart"][str(self.book.pk)], 2)

    def test_shop_page_displays_rating_and_add_to_cart_action(self):
        self.book.rating = 4
        self.book.save()

        response = self.client.get(reverse("shop"))

        self.assertContains(response, "4.0/5")
        self.assertContains(response, "Add to cart")