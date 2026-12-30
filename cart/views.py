from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from books.models import Book
from .services import get_cart_items


def cart_detail(request):
    items, total = get_cart_items(request)
    return render(request, "cart/detail.html", {"items": items, "total": total})


@require_POST
def cart_add(request, book_id):
    book = get_object_or_404(Book, pk=book_id, is_available=True)
    if book.stock < 1:
        messages.error(request, "That book is currently out of stock.")
        return redirect("cart:detail")

    try:
        quantity = max(1, int(request.POST.get("quantity", 1)))
    except (TypeError, ValueError):
        quantity = 1

    cart = request.session.setdefault("cart", {})
    key = str(book.pk)
    quantity = min(cart.get(key, 0) + quantity, book.stock)
    cart[key] = quantity
    request.session.modified = True
    messages.success(request, f"Added {book.title} to your cart.")
    return redirect("cart:detail")


@require_POST
def cart_update(request, book_id):
    cart = request.session.get("cart", {})
    key = str(book_id)
    if key not in cart:
        return redirect("cart:detail")

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1

    if quantity < 1:
        cart.pop(key, None)
    else:
        book = get_object_or_404(Book, pk=book_id, is_available=True)
        if book.stock < 1:
            cart.pop(key, None)
            messages.error(request, f"{book.title} is currently out of stock.")
        else:
            cart[key] = min(quantity, book.stock)

    request.session["cart"] = cart
    messages.success(request, "Cart updated.")
    return redirect("cart:detail")


@require_POST
def cart_remove(request, book_id):
    cart = request.session.get("cart", {})
    cart.pop(str(book_id), None)
    request.session["cart"] = cart
    messages.success(request, "Book removed from your cart.")
    return redirect("cart:detail")
