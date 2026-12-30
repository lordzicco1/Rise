from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from books.views import BookListView
from config.views import health_check

urlpatterns = [
    path("healthz/", health_check, name="health_check"),
    path("admin/", admin.site.urls),
    path("shop/", BookListView.as_view(), name="shop"),
    path("cart/", include("cart.urls")),
    path("orders/", include("orders.urls")),
    path("books/", include("books.urls")),
    path("", include("storefront.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
