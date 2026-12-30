from django.shortcuts import render
from django.db.models import Avg, Count

from books.models import Book


def home(request):
    available_books = Book.objects.filter(is_available=True)
    genres = (
        available_books.exclude(genre="")
        .order_by("genre")
        .values_list("genre", flat=True)
        .distinct()
    )
    return render(
        request,
        "storefront/home.html",
        {
            "new_releases": available_books.annotate(
                customer_rating=Avg("customer_ratings__rating"),
                customer_rating_count=Count("customer_ratings"),
            ).order_by("-created_at", "title")[:5],
            "genres": genres,
        },
    )
