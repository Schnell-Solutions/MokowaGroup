from django import forms
from django.core.exceptions import ValidationError

from .forms import INQUIRY_TYPE_CHOICES, OWNER_INTEREST_CHOICES
from .models import (
    Article,
    CaseStudy,
    ComparisonRow,
    FAQ,
    GuestInquiry,
    OwnerInquiry,
    ProofStat,
    Property,
    PropertyCategory,
    RoadmapStep,
    TeamMember,
    Testimonial,
)


def _slug_taken_elsewhere(slug, *, exclude_article=None, exclude_case=None):
    articles = Article.objects.filter(slug=slug)
    cases = CaseStudy.objects.filter(slug=slug)
    if exclude_article is not None and exclude_article.pk:
        articles = articles.exclude(pk=exclude_article.pk)
    if exclude_case is not None and exclude_case.pk:
        cases = cases.exclude(pk=exclude_case.pk)
    if articles.exists():
        return "An article already uses this slug. Choose another so insight URLs stay unique."
    if cases.exists():
        return "A case study already uses this slug. Choose another so insight URLs stay unique."
    return ""


def _ensure_list(value, label):
    if value in (None, ""):
        return []
    if not isinstance(value, list):
        raise ValidationError(f"{label} must be a JSON list, e.g. [].")
    return value


def _ensure_str_list(value, label):
    items = _ensure_list(value, label)
    cleaned = []
    for i, item in enumerate(items, start=1):
        if not isinstance(item, str) or not item.strip():
            raise ValidationError(f"{label} item {i} must be a non-empty string.")
        cleaned.append(item.strip())
    return cleaned


def _ensure_dict_list(value, label, required_keys, optional_keys=()):
    items = _ensure_list(value, label)
    allowed = set(required_keys) | set(optional_keys)
    cleaned = []
    for i, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            raise ValidationError(f"{label} item {i} must be an object/dict.")
        missing = [key for key in required_keys if key not in item or item[key] in (None, "")]
        if missing:
            raise ValidationError(
                f"{label} item {i} is missing: {', '.join(missing)}."
            )
        unknown = [key for key in item.keys() if key not in allowed]
        if unknown:
            raise ValidationError(
                f"{label} item {i} has unknown keys: {', '.join(unknown)}. "
                f"Allowed: {', '.join(sorted(allowed))}."
            )
        cleaned.append({key: item[key] for key in allowed if key in item})
    return cleaned


class PropertyCategoryAdminForm(forms.ModelForm):
    class Meta:
        model = PropertyCategory
        fields = "__all__"
        help_texts = {
            "slug": "Generated automatically from the label. Used in portfolio filters.",
            "sort_order": "Lower numbers appear first.",
        }


class PropertyAdminForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = "__all__"
        help_texts = {
            "nav_label": "Short label in header/footer (e.g. “Silver Rock”). Falls back to name.",
            "category_label": "Shown on cards. Usually matches the category name.",
            "keys": "Guest-facing size line, e.g. “24 keys” or “12 cottages”.",
            "image": "Upload JPG/PNG/WebP — new uploads are stored as WebP.",
            "facts": 'JSON list of {"label": "Rooms", "value": "24 keys"} objects.',
            "guest_points": 'JSON list of strings, e.g. ["Beach restaurant", "Transfers"]',
            "accommodations": (
                'JSON list of {"name", "detail"} objects. Optional: "size", '
                '"image" (static path, e.g. images/edge/rooms.webp).'
            ),
            "facilities": 'JSON list of strings, e.g. ["Pool", "Wi-Fi"]',
            "latitude": "Optional. Map needs both latitude and longitude.",
            "longitude": "Optional. Map needs both latitude and longitude.",
            "sort_order": "Lower numbers appear first on the site.",
        }
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 3}),
            "guest_narrative": forms.Textarea(attrs={"rows": 4}),
            "ops_highlight": forms.Textarea(attrs={"rows": 3}),
            "directions": forms.Textarea(attrs={"rows": 3}),
            "proof": forms.TextInput(attrs={"size": 80}),
        }

    def clean_facts(self):
        return _ensure_dict_list(
            self.cleaned_data.get("facts"),
            "Facts",
            required_keys=("label", "value"),
        )

    def clean_guest_points(self):
        return _ensure_str_list(self.cleaned_data.get("guest_points"), "Guest points")

    def clean_accommodations(self):
        return _ensure_dict_list(
            self.cleaned_data.get("accommodations"),
            "Accommodations",
            required_keys=("name", "detail"),
            optional_keys=("size", "image"),
        )

    def clean_facilities(self):
        return _ensure_str_list(self.cleaned_data.get("facilities"), "Facilities")

    def clean(self):
        cleaned = super().clean()
        lat = cleaned.get("latitude")
        lon = cleaned.get("longitude")
        if (lat is None) ^ (lon is None):
            raise ValidationError(
                "Provide both latitude and longitude for the map, or leave both blank."
            )
        return cleaned


class ArticleAdminForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = "__all__"
        help_texts = {
            "body": 'JSON list of paragraph strings, e.g. ["First paragraph.", "Second."]',
            "image": "Upload JPG/PNG/WebP — new uploads are stored as WebP.",
            "read_time": 'Shown on cards, e.g. "6 min read".',
            "sort_order": "Used when published dates match. Lower first.",
        }
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 3}),
            "title": forms.TextInput(attrs={"size": 80}),
        }

    def clean_body(self):
        return _ensure_str_list(self.cleaned_data.get("body"), "Body")

    def clean_slug(self):
        slug = self.cleaned_data.get("slug")
        message = _slug_taken_elsewhere(slug, exclude_article=self.instance)
        if message:
            raise ValidationError(message)
        return slug


class CaseStudyAdminForm(forms.ModelForm):
    class Meta:
        model = CaseStudy
        fields = "__all__"
        help_texts = {
            "property_ref": "Optional link to a portfolio property. Auto-fills property name if blank.",
            "property_name": "Display name on the case study (can differ from the linked property).",
            "outcomes": (
                'JSON list of {"label", "before", "after", "note"} objects. '
                '"note" is optional.'
            ),
            "image": "Upload JPG/PNG/WebP — new uploads are stored as WebP.",
            "is_featured": "Only one case study should be featured. Saving as featured clears others.",
        }
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 3}),
            "asset_profile": forms.Textarea(attrs={"rows": 4}),
            "challenge": forms.Textarea(attrs={"rows": 4}),
            "intervention": forms.Textarea(attrs={"rows": 4}),
            "title": forms.TextInput(attrs={"size": 80}),
        }

    def clean_outcomes(self):
        return _ensure_dict_list(
            self.cleaned_data.get("outcomes"),
            "Outcomes",
            required_keys=("label", "before", "after"),
            optional_keys=("note",),
        )

    def clean_slug(self):
        slug = self.cleaned_data.get("slug")
        message = _slug_taken_elsewhere(slug, exclude_case=self.instance)
        if message:
            raise ValidationError(message)
        return slug


class TeamMemberAdminForm(forms.ModelForm):
    class Meta:
        model = TeamMember
        fields = "__all__"
        help_texts = {
            "initials": "Fallback avatar letters if the photo is missing (e.g. MM).",
            "photo": "Upload JPG/PNG/WebP — new uploads are stored as WebP.",
            "social_links": (
                'JSON list of {"network", "url", "label"} objects. '
                "network: linkedin | facebook | instagram."
            ),
            "sort_order": "Lower numbers appear first.",
        }
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_social_links(self):
        items = _ensure_dict_list(
            self.cleaned_data.get("social_links"),
            "Social links",
            required_keys=("network", "url", "label"),
        )
        allowed = {"linkedin", "facebook", "instagram"}
        for i, item in enumerate(items, start=1):
            network = str(item["network"]).strip().lower()
            if network not in allowed:
                raise ValidationError(
                    f"Social links item {i}: network must be one of "
                    f"{', '.join(sorted(allowed))}."
                )
            item["network"] = network
        return items


class ProofStatAdminForm(forms.ModelForm):
    class Meta:
        model = ProofStat
        fields = "__all__"
        help_texts = {
            "value": "Short figure shown large, e.g. 3 or 54.",
            "label": "Caption under the figure.",
            "sort_order": "Lower numbers appear first on About.",
        }


class TestimonialAdminForm(forms.ModelForm):
    class Meta:
        model = Testimonial
        fields = "__all__"
        help_texts = {
            "quote": "Owner quote on the home page. Keep it to 1–3 sentences.",
            "role": "Line under the name, e.g. Owner · Serviced apartments, Nairobi.",
            "photo": "Optional owner photo shown beside the name.",
            "related_property": "Property card shown next to this quote on Home.",
            "sort_order": "Lower numbers appear first on Home.",
        }
        widgets = {
            "quote": forms.Textarea(attrs={"rows": 4}),
        }


class FAQAdminForm(forms.ModelForm):
    class Meta:
        model = FAQ
        fields = "__all__"
        help_texts = {
            "question": "Shown as the accordion title on the home page Q&A.",
            "answer": "Short plain answer. One or two paragraphs is enough.",
            "sort_order": "Lower numbers appear first on Home.",
        }
        widgets = {
            "answer": forms.Textarea(attrs={"rows": 4}),
        }


class ComparisonRowAdminForm(forms.ModelForm):
    class Meta:
        model = ComparisonRow
        fields = "__all__"
        help_texts = {
            "criteria": "Left column on the Solutions compare table.",
            "lease": "Master lease column.",
            "management": "Hotel management column.",
            "sort_order": "Lower numbers appear first.",
        }


class RoadmapStepAdminForm(forms.ModelForm):
    class Meta:
        model = RoadmapStep
        fields = "__all__"
        help_texts = {
            "copy": "One short paragraph for this onboarding step.",
            "sort_order": "Lower numbers appear first (shown as 01, 02…).",
        }
        widgets = {
            "copy": forms.Textarea(attrs={"rows": 3}),
        }


class OwnerInquiryAdminForm(forms.ModelForm):
    interest = forms.ChoiceField(choices=OWNER_INTEREST_CHOICES)

    class Meta:
        model = OwnerInquiry
        fields = "__all__"


class GuestInquiryAdminForm(forms.ModelForm):
    inquiry_type = forms.ChoiceField(choices=INQUIRY_TYPE_CHOICES)

    class Meta:
        model = GuestInquiry
        fields = "__all__"
