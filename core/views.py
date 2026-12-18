from django.conf import settings
from django.core.mail import send_mail
from django.db import DatabaseError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import GuestInquiryForm, OwnerInquiryForm
from .models import (
    Article,
    CaseStudy,
    ComparisonRow,
    FAQ,
    ProofStat,
    Property,
    PropertyCategory,
    RoadmapStep,
    TeamMember,
    Testimonial,
)
from .ratelimit import client_ip, is_rate_limited


def _qs(model, **filters):
    """Evaluate a queryset; return [] if migrations have not been applied."""
    try:
        return list(model.objects.filter(**filters))
    except DatabaseError:
        return []


def _testimonials():
    try:
        return list(
            Testimonial.objects.filter(is_published=True).select_related("related_property")
        )
    except DatabaseError:
        return []


def home(request):
    try:
        properties = list(
            Property.objects.filter(is_published=True).select_related("category")
        )
    except DatabaseError:
        properties = []
    return render(
        request,
        "core/home.html",
        {
            "properties": properties,
            "testimonials": _testimonials(),
            "faqs": _qs(FAQ, is_published=True),
        },
    )


def about(request):
    return render(
        request,
        "core/about.html",
        {
            "team": TeamMember.objects.filter(is_published=True),
            "partnerships_email": settings.PARTNERSHIPS_EMAIL,
            "proof_stats": ProofStat.objects.filter(is_published=True),
        },
    )


def solutions(request):
    return render(
        request,
        "core/solutions.html",
        {
            "comparison_rows": ComparisonRow.objects.all(),
            "roadmap_steps": RoadmapStep.objects.all(),
        },
    )


def privacy(request):
    return render(request, "core/privacy.html")


def terms(request):
    return render(request, "core/terms.html")


def portfolio(request):
    categories = [{"id": "all", "label": "All Properties"}] + [
        {"id": cat.slug, "label": cat.label}
        for cat in PropertyCategory.objects.all()
    ]
    return render(
        request,
        "core/portfolio.html",
        {
            "properties": Property.objects.filter(is_published=True).select_related(
                "category"
            ),
            "categories": categories,
        },
    )


def property_detail(request, slug):
    prop = get_object_or_404(
        Property.objects.select_related("category").prefetch_related(
            "gallery_images"
        ),
        slug=slug,
        is_published=True,
    )

    map_embed_url = ""
    coords = prop.coords
    if coords:
        lat, lon = coords
        delta = 0.045
        map_embed_url = (
            "https://www.openstreetmap.org/export/embed.html?"
            f"bbox={lon - delta}%2C{lat - delta}%2C{lon + delta}%2C{lat + delta}"
            f"&layer=mapnik&marker={lat}%2C{lon}"
        )

    return render(
        request,
        "core/property_detail.html",
        {
            "property": prop,
            "map_embed_url": map_embed_url,
        },
    )


def insights(request):
    featured = (
        CaseStudy.objects.filter(is_published=True, is_featured=True)
        .order_by("-published_at", "sort_order")
        .first()
    )
    if featured is None:
        featured = (
            CaseStudy.objects.filter(is_published=True)
            .order_by("-published_at", "sort_order")
            .first()
        )

    articles = list(Article.objects.filter(is_published=True))
    case_studies = list(CaseStudy.objects.filter(is_published=True))
    if featured is not None:
        case_studies = [item for item in case_studies if item.pk != featured.pk]

    # Everything not in the featured slot: articles + remaining case studies.
    insight_list = sorted(
        articles + case_studies,
        key=lambda item: (-item.published_at.toordinal(), item.sort_order, item.title),
    )

    return render(
        request,
        "core/insights.html",
        {
            "case_study": featured,
            "insight_list": insight_list,
        },
    )


def insight_detail(request, slug):
    case_study = CaseStudy.objects.filter(slug=slug, is_published=True).first()
    if case_study is not None:
        return render(
            request,
            "core/case_study_detail.html",
            {"case_study": case_study},
        )

    article = Article.objects.filter(slug=slug, is_published=True).first()
    if article is None:
        raise Http404("Insight not found")

    return render(request, "core/insight_detail.html", {"article": article})


def contact(request):
    active_tab = request.GET.get("tab", "owner")
    if active_tab not in {"owner", "guest"}:
        active_tab = "owner"

    owner_form = OwnerInquiryForm(prefix="owner")
    guest_form = GuestInquiryForm(prefix="guest")

    initial_property = request.GET.get("property", "")
    if initial_property:
        guest_form = GuestInquiryForm(
            prefix="guest",
            initial={"property_interest": initial_property},
        )

    form_error = ""

    if request.method == "POST":
        form_type = request.POST.get("form_type", "owner")
        active_tab = form_type if form_type in {"owner", "guest"} else "owner"

        # Honeypot: bots that fill the hidden field get a fake success.
        honeypot_name = f"{active_tab}-company_website"
        if request.POST.get(honeypot_name) or request.POST.get("company_website"):
            return redirect(f"{request.path}?tab={active_tab}&thanks=1")

        ip = client_ip(request)
        if is_rate_limited(
            namespace="contact-ip",
            value=ip,
            limit=getattr(settings, "CONTACT_RATE_LIMIT", 5),
            window_seconds=getattr(settings, "CONTACT_RATE_WINDOW", 3600),
        ):
            form_error = (
                "Too many submissions from this network. "
                "Please wait a bit and try again, or email us directly."
            )
            if form_type == "guest":
                guest_form = GuestInquiryForm(request.POST, prefix="guest")
            else:
                owner_form = OwnerInquiryForm(request.POST, prefix="owner")
        elif form_type == "guest":
            guest_form = GuestInquiryForm(request.POST, prefix="guest")
            if guest_form.is_valid():
                email = guest_form.cleaned_data["email"].lower()
                if is_rate_limited(
                    namespace="contact-email",
                    value=email,
                    limit=3,
                    window_seconds=getattr(settings, "CONTACT_RATE_WINDOW", 3600),
                ):
                    form_error = (
                        "This email has submitted too many inquiries recently. "
                        "Please wait and try again later."
                    )
                else:
                    inquiry = guest_form.save()
                    _send_inquiry_email(
                        subject="Mokawa guest / event inquiry",
                        recipient=settings.RESERVATIONS_EMAIL,
                        cleaned={
                            "full_name": inquiry.full_name,
                            "email": inquiry.email,
                            "phone": inquiry.phone,
                            "property_interest": inquiry.property_interest,
                            "inquiry_type": inquiry.inquiry_type,
                            "check_in": inquiry.check_in,
                            "check_out": inquiry.check_out,
                            "guest_count": inquiry.guest_count,
                            "message": inquiry.message,
                        },
                    )
                    return redirect(f"{request.path}?tab=guest&thanks=1")
        else:
            owner_form = OwnerInquiryForm(request.POST, prefix="owner")
            if owner_form.is_valid():
                email = owner_form.cleaned_data["email"].lower()
                if is_rate_limited(
                    namespace="contact-email",
                    value=email,
                    limit=3,
                    window_seconds=getattr(settings, "CONTACT_RATE_WINDOW", 3600),
                ):
                    form_error = (
                        "This email has submitted too many inquiries recently. "
                        "Please wait and try again later."
                    )
                else:
                    inquiry = owner_form.save()
                    _send_inquiry_email(
                        subject="Mokawa property assessment request",
                        recipient=settings.PARTNERSHIPS_EMAIL,
                        cleaned={
                            "full_name": inquiry.full_name,
                            "email": inquiry.email,
                            "phone": inquiry.phone,
                            "property_name": inquiry.property_name,
                            "room_count": inquiry.room_count,
                            "interest": inquiry.interest,
                            "note": inquiry.note,
                        },
                    )
                    return redirect(f"{request.path}?tab=owner&thanks=1")

    _style_form(owner_form)
    _style_form(guest_form)

    return render(
        request,
        "core/contact.html",
        {
            "active_tab": active_tab,
            "owner_form": owner_form,
            "guest_form": guest_form,
            "partnerships_email": settings.PARTNERSHIPS_EMAIL,
            "reservations_email": settings.RESERVATIONS_EMAIL,
            "show_thanks": request.GET.get("thanks") == "1",
            "form_error": form_error,
        },
    )


def _style_form(form):
    for name, field in form.fields.items():
        if name == "company_website":
            continue
        css = "field__control"
        if field.widget.__class__.__name__ == "Textarea":
            css += " field__control--textarea"
        existing = field.widget.attrs.get("class", "")
        field.widget.attrs["class"] = f"{existing} {css}".strip()
        field.widget.attrs.setdefault("placeholder", field.label)

        bound = form[name]
        error_id = f"{bound.id_for_label}-error"
        described_by = []
        existing_described = field.widget.attrs.get("aria-describedby", "")
        if existing_described:
            described_by.extend(existing_described.split())
        if bound.errors:
            field.widget.attrs["aria-invalid"] = "true"
            if error_id not in described_by:
                described_by.append(error_id)
        if described_by:
            field.widget.attrs["aria-describedby"] = " ".join(described_by)


def _send_inquiry_email(*, subject, recipient, cleaned):
    lines = [f"{key.replace('_', ' ').title()}: {value}" for key, value in cleaned.items()]
    body = "\n".join(lines)
    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            fail_silently=True,
        )
    except Exception:
        # Form still succeeds; email may be unconfigured in local/dev.
        pass
