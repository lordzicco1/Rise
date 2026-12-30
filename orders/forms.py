from django import forms


INPUT_CLASSES = (
    "mt-1 block min-h-12 w-full rounded-xl border border-[#dfe4dc] "
    "bg-white px-4 text-sm text-ink outline-forest"
)


class CheckoutForm(forms.Form):
    full_name = forms.CharField(
        label="Full name",
        max_length=160,
        widget=forms.TextInput(attrs={"class": INPUT_CLASSES, "autocomplete": "name"}),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": INPUT_CLASSES, "autocomplete": "email"})
    )
    phone = forms.CharField(
        label="Phone number",
        max_length=40,
        widget=forms.TelInput(attrs={"class": INPUT_CLASSES, "autocomplete": "tel"}),
    )
    delivery_address = forms.CharField(
        label="Delivery address",
        widget=forms.Textarea(
            attrs={
                "class": INPUT_CLASSES + " py-3",
                "rows": 4,
                "autocomplete": "street-address",
            }
        ),
    )
