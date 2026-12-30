from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Book, CustomerRating


class BookRatingTests(TestCase):
    def test_rating_can_be_set_from_one_to_five(self):
        book = Book(
            title="A Quiet Chapter",
            author="A. Reader",
            price="12.50",
            rating=5,
        )

        book.full_clean()
        book.save()

        self.assertEqual(Book.objects.get(pk=book.pk).rating, 5)

    def test_rating_above_five_is_rejected(self):
        book = Book(
            title="A Quiet Chapter",
            author="A. Reader",
            price="12.50",
            rating=6,
        )

        with self.assertRaises(ValidationError):
            book.full_clean()


class CustomerRatingTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title="A Quiet Chapter",
            author="A. Reader",
            price="12.50",
            stock=2,
        )
        self.url = self.book.get_absolute_url()

    def test_customer_can_rate_and_update_their_rating(self):
        self.client.post(
            self.url,
            {
                "display_name": "Reader Example",
                "email": "Reader@Example.com",
                "rating": "4.5",
                "comment": "A lovely read.",
            },
        )
        self.client.post(
            self.url,
            {
                "display_name": "Reader Example",
                "email": "reader@example.com",
                "rating": "5.0",
                "comment": "Even better on rereading.",
            },
        )

        self.assertEqual(CustomerRating.objects.filter(book=self.book).count(), 1)
        rating = CustomerRating.objects.get(book=self.book)
        self.assertEqual(rating.rating, 5)
        self.assertEqual(rating.comment, "Even better on rereading.")

        response = self.client.get(self.url)
        self.assertContains(response, "Average customer rating 5.0 out of 5")
        self.assertContains(response, "from 1 customer rating")

    def test_customer_rating_above_five_is_rejected(self):
        response = self.client.post(
            self.url,
            {
                "display_name": "Reader Example",
                "email": "reader@example.com",
                "rating": "5.1",
                "comment": "Too many stars.",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(CustomerRating.objects.filter(book=self.book).count(), 0)