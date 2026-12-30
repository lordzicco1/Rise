from django.urls import path

from . import views

app_name = "orders"
urlpatterns = [
    path("checkout/", views.checkout, name="checkout"),
    path("confirmation/<uuid:reference>/", views.order_confirmation, name="confirmation"),
]
