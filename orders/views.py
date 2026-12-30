from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from cart.services import get_cart_items

from .forms import CheckoutForm
from .models import Order, OrderItem


def checkout(request):
    items, subtotal = get_cart_items(request)
    if not items:
        messages.info(request, "Add a book to your cart before checking out.")
        return redirect("cart:detail")

    form = CheckoutForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        unavailable = [item for item in items if item["quantity"] > item["book"].stock]
        if unavailable:
            messages.error(request, "Stock changed while you were checking out. Review your cart.")
            return redirect("cart:detail")

        with transaction.atomic():
            order = Order.objects.create(
                full_name=form.cleaned_data["full_name"],
                email=form.cleaned_data["email"],
                phone=form.cleaned_data["phone"],
                delivery_address=form.cleaned_data["delivery_address"],
                subtotal=subtotal,
            )
            OrderItem.objects.bulk_create(
                [
                    OrderItem(
                        order=order,
                        book=item["book"],
                        title=item["book"].title,
                        unit_price=item["book"].price,
                        quantity=item["quantity"],
                    )
                    for item in items
                ]
            )

        request.session["cart"] = {}
        return redirect("orders:confirmation", reference=order.reference)

    return render(request, "orders/checkout.html", {"form": form, "items": items, "subtotal": subtotal})


def order_confirmation(request, reference):
    order = get_object_or_404(Order.objects.prefetch_related("items"), reference=reference)
    return render(request, "orders/confirmation.html", {"order": order})
