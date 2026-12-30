from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Book(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    author = models.CharField(max_length=160, db_index=True)
    description = models.TextField(blank=True)
    genre = models.CharField(max_length=80, blank=True, db_index=True)
    isbn = models.CharField("ISBN", max_length=20, blank=True)
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    cover_image = models.ImageField(upload_to="books/covers/", blank=True)
    published_date = models.DateField(blank=True, null=True)
    rating = models.DecimalField(
        "Editorial rating",
        max_digits=2,
        decimal_places=1,
        blank=True,
        null=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Editorial rating out of 5 stars. Leave blank if unrated.",
    )
    stock = models.PositiveIntegerField(default=0)
    is_available = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]
        indexes = [models.Index(fields=["is_available", "genre"], name="books_avail_genre_idx")]

    def __str__(self):
        return f"{self.title} by {self.author}"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title) or "book"
            self.slug = base_slug[:220]
            suffix = 2
            while type(self).objects.exclude(pk=self.pk).filter(slug=self.slug).exists():
                suffix_text = f"-{suffix}"
                self.slug = f"{base_slug[:220 - len(suffix_text)]}{suffix_text}"
                suffix += 1
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("books:detail", kwargs={"slug": self.slug})

    @property
    def rating_percent(self):
        rating = getattr(self, "customer_rating", None)
        if rating is None:
            rating = self.rating
        return rating * 20 if rating is not None else 0


class CustomerRating(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="customer_ratings")
    display_name = models.CharField(max_length=100)
    email = models.EmailField()
    rating = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    comment = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["book", "email"], name="unique_customer_book_rating")
        ]

    def __str__(self):
        return f"{self.rating}/5 for {self.book.title} by {self.display_name}"

