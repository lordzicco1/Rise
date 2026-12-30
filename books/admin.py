from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import Book, CustomerRating


@admin.register(Book)
class BookAdmin(ModelAdmin):
    list_display = ("title", "author", "genre", "rating", "price", "stock", "is_available")
    list_filter = ("is_available", "genre", "published_date")
    list_editable = ("rating", "price", "stock", "is_available")
    search_fields = ("title", "author", "genre", "isbn")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "updated_at")
    ordering = ("title",)


@admin.register(CustomerRating)
class CustomerRatingAdmin(ModelAdmin):
    list_display = ("book", "display_name", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("book__title", "display_name", "email", "comment")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("-created_at",)
