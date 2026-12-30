from decimal import Decimal

from django import forms


RATING_INPUT_CLASSES = (
    "mt-1 block min-h-11 rounded-xl border border-[#dfe4dc] bg-white px-4 "
    "text-sm text-ink outline-forest"
)
TEXT_INPUT_CLASSES = (
    "mt-1 block min-h-11 w-full rounded-xl border border-[#dfe4dc] bg-white "
    "px-4 text-sm text-ink outline-forest"
)


class CustomerRatingForm(forms.Form):
    display_name = forms.CharField(
        label="Your name",
        max_length=100,
        widget=forms.TextInput(attrs={"class": TEXT_INPUT_CLASSES, "autocomplete": "name"}),
    )
    email = forms.EmailField(
        label="Email address",
        widget=forms.EmailInput(attrs={"class": TEXT_INPUT_CLASSES, "autocomplete": "email"}),
    )
    rating = forms.DecimalField(
        label="Your rating",
        min_value=Decimal("1.0"),
        max_value=Decimal("5.0"),
        max_digits=2,
        decimal_places=1,
        widget=forms.NumberInput(
            attrs={"class": RATING_INPUT_CLASSES, "min": "1", "max": "5", "step": "0.1"}
        ),
    )
    comment = forms.CharField(
        label="Comment (optional)",
        max_length=500,
        required=False,
        widget=forms.Textarea(
            attrs={"class": TEXT_INPUT_CLASSES + " py-3", "rows": 3, "placeholder": "What did you think?"}
        ),
    )

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()
