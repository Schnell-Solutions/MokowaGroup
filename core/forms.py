from django import forms
from django.utils import timezone

from .models import GuestInquiry, OwnerInquiry, Property


def honeypot_field():
    return forms.CharField(
        required=False,
        label="Company website",
        widget=forms.TextInput(
            attrs={
                "autocomplete": "off",
                "tabindex": "-1",
                "aria-hidden": "true",
                "class": "hp-field",
            }
        ),
    )


OWNER_INTEREST_CHOICES = [
    ("lease", "Master lease"),
    ("management", "Management"),
    ("turnaround", "Launch / turnaround"),
    ("unsure", "Not sure yet"),
]

INQUIRY_TYPE_CHOICES = [
    ("stay", "Room / stay"),
    ("corporate", "Corporate / retreat"),
    ("event", "Wedding or private event"),
    ("other", "Other"),
]


def property_interest_choices():
    choices = [
        (prop.slug, f"{prop.name} ({prop.location_short})")
        for prop in Property.objects.filter(is_published=True)
    ]
    choices.append(("general", "Multiple / general"))
    return choices


class OwnerInquiryForm(forms.ModelForm):
    interest = forms.ChoiceField(
        label="What are you looking for?",
        choices=OWNER_INTEREST_CHOICES,
    )
    room_count = forms.IntegerField(
        label="Approx. rooms / units",
        min_value=1,
        required=False,
    )
    note = forms.CharField(
        label="Anything else we should know?",
        widget=forms.Textarea(attrs={"rows": 3}),
        required=False,
    )
    company_website = honeypot_field()

    class Meta:
        model = OwnerInquiry
        fields = [
            "full_name",
            "email",
            "phone",
            "property_name",
            "room_count",
            "interest",
            "note",
        ]
        labels = {
            "full_name": "Full name",
            "email": "Email",
            "phone": "Phone / WhatsApp",
            "property_name": "Property name or location",
        }
        help_texts = {
            "property_name": "Town or property name is enough to start.",
        }


class GuestInquiryForm(forms.ModelForm):
    property_interest = forms.ChoiceField(label="Property")
    inquiry_type = forms.ChoiceField(
        label="What are you booking?",
        choices=INQUIRY_TYPE_CHOICES,
    )
    check_in = forms.DateField(
        label="Check-in",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    check_out = forms.DateField(
        label="Check-out",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    guest_count = forms.IntegerField(
        label="Guests",
        min_value=1,
        required=False,
        widget=forms.NumberInput(attrs={"min": "1", "inputmode": "numeric"}),
    )
    message = forms.CharField(
        label="Special requests",
        widget=forms.Textarea(
            attrs={
                "rows": 3,
                "placeholder": "Early check-in, dietary needs, celebration, accessibility…",
            }
        ),
        required=False,
    )
    company_website = honeypot_field()

    class Meta:
        model = GuestInquiry
        fields = [
            "property_interest",
            "check_in",
            "check_out",
            "guest_count",
            "inquiry_type",
            "full_name",
            "email",
            "phone",
            "message",
        ]
        labels = {
            "full_name": "Full name",
            "email": "Email",
            "phone": "Phone / WhatsApp",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["property_interest"].choices = property_interest_choices()
        today = timezone.localdate().isoformat()
        self.fields["check_in"].widget.attrs["min"] = today
        self.fields["check_out"].widget.attrs["min"] = today

    def clean(self):
        cleaned = super().clean()
        check_in = cleaned.get("check_in")
        check_out = cleaned.get("check_out")
        inquiry_type = cleaned.get("inquiry_type")

        if inquiry_type == "stay":
            if not check_in:
                self.add_error("check_in", "Add a check-in date for a stay.")
            if not check_out:
                self.add_error("check_out", "Add a check-out date for a stay.")
            if not cleaned.get("guest_count"):
                self.add_error("guest_count", "How many guests are staying?")

        if check_in and check_out and check_out <= check_in:
            self.add_error("check_out", "Check-out must be after check-in.")

        return cleaned
