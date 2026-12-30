from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = ("book", "title", "unit_price", "quantity")


@admin.register(Order)
class OrderAdmin(ModelAdmin):
    list_display = ("reference", "full_name", "email", "status", "subtotal", "created_at")
    list_filter = ("status", "created_at")
    list_editable = ("status",)
    search_fields = ("full_name", "email", "phone")
    readonly_fields = ("reference", "subtotal", "created_at")
    inlines = (OrderItemInline,)
    ordering = ("-created_at",)
