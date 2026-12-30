from decimal import Decimal, ROUND_HALF_UP

from django.contrib import messages
from django.db.models import Avg, Count, Q
from django.shortcuts import redirect
from django.views.generic import DetailView, ListView

from .forms import CustomerRatingForm
from .models import Book, CustomerRating


class BookListView(ListView):
    model = Book
    template_name = "books/book_list.html"
    context_object_name = "books"
    paginate_by = 12

    def get_queryset(self):
        queryset = Book.objects.filter(is_available=True).annotate(
            customer_rating=Avg("customer_ratings__rating"),
            customer_rating_count=Count("customer_ratings"),
        )
        query = self.request.GET.get("q", "").strip()
        genre = self.request.GET.get("genre", "").strip()
        sort = self.request.GET.get("sort", "title")

        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(author__icontains=query)
                | Q(genre__icontains=query)
                | Q(isbn__icontains=query)
            )
        if genre:
            queryset = queryset.filter(genre=genre)
        ordering = {
            "title": "title",
            "new": "-created_at",
            "price": "price",
        }.get(sort, "title")
        return queryset.order_by(ordering, "title")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["query"] = self.request.GET.get("q", "").strip()
        context["selected_genre"] = self.request.GET.get("genre", "").strip()
        context["selected_sort"] = self.request.GET.get("sort", "title")
        context["genres"] = (
            Book.objects.filter(is_available=True)
            .exclude(genre="")
            .order_by("genre")
            .values_list("genre", flat=True)
            .distinct()
        )
        return context


class BookDetailView(DetailView):
    model = Book
    template_name = "books/book_detail.html"
    context_object_name = "book"

    def get_queryset(self):
        return Book.objects.filter(is_available=True).annotate(
            customer_rating=Avg("customer_ratings__rating"),
            customer_rating_count=Count("customer_ratings"),
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        average = self.object.customer_rating
        context["customer_rating"] = (
            average.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            if average is not None
            else None
        )
        context["customer_rating_count"] = self.object.customer_rating_count
        context["customer_ratings"] = self.object.customer_ratings.all()[:5]
        context.setdefault("rating_form", CustomerRatingForm())
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = CustomerRatingForm(request.POST)
        if form.is_valid():
            _, created = CustomerRating.objects.update_or_create(
                book=self.object,
                email=form.cleaned_data["email"],
                defaults={
                    "display_name": form.cleaned_data["display_name"],
                    "rating": form.cleaned_data["rating"],
                    "comment": form.cleaned_data["comment"],
                },
            )
            message = "Thanks for rating this book." if created else "Your rating has been updated."
            messages.success(request, message)
            return redirect(self.object.get_absolute_url())

        context = self.get_context_data(rating_form=form)
        return self.render_to_response(context)
