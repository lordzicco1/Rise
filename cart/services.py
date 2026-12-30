from books.models import Book


def get_cart_items(request):
    cart = request.session.get("cart", {})
    books = Book.objects.filter(
        pk__in=cart.keys(),
        is_available=True,
        stock__gt=0,
    )
    items = []
    clean_cart = {}
    total = 0

    for book in books:
        try:
            quantity = int(cart.get(str(book.pk), 0))
        except (TypeError, ValueError):
            continue
        if quantity < 1:
            continue

        quantity = min(quantity, book.stock)
        subtotal = book.price * quantity
        clean_cart[str(book.pk)] = quantity
        items.append({"book": book, "quantity": quantity, "subtotal": subtotal})
        total += subtotal

    if clean_cart != cart:
        request.session["cart"] = clean_cart
    return items, total
