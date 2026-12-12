from django.conf import settings
from django.db import DatabaseError
from django.templatetags.static import static

from .models import Property


def site_nav(request):
    site_url = getattr(settings, "SITE_URL", "").rstrip("/")
    default_og = getattr(settings, "DEFAULT_OG_IMAGE", "images/properties/hero-coastal.webp")
    try:
        og_image_path = static(default_og)
    except ValueError:
        # Manifest missing (DEBUG=False without collectstatic) — don't take down every page.
        og_image_path = f"{settings.STATIC_URL}{default_og.lstrip('/')}"
    if site_url:
        og_image = f"{site_url}{og_image_path}"
    else:
        og_image = request.build_absolute_uri(og_image_path)

    contact_phone = getattr(settings, "CONTACT_PHONE", "") or ""
    contact_phone_display = (
        getattr(settings, "CONTACT_PHONE_DISPLAY", "") or contact_phone
    )
    social_links = [
        {"label": "LinkedIn", "url": getattr(settings, "SOCIAL_LINKEDIN", "") or ""},
        {"label": "Facebook", "url": getattr(settings, "SOCIAL_FACEBOOK", "") or ""},
        {"label": "Instagram", "url": getattr(settings, "SOCIAL_INSTAGRAM", "") or ""},
    ]
    social_links = [item for item in social_links if item["url"]]

    try:
        nav_properties = list(
            Property.objects.filter(is_published=True).select_related("category")
        )
    except DatabaseError:
        # Migrations not applied yet — keep the site from hard-crashing.
        nav_properties = []

    return {
        "nav_properties": nav_properties,
        "partnerships_email": settings.PARTNERSHIPS_EMAIL,
        "reservations_email": settings.RESERVATIONS_EMAIL,
        "contact_phone": contact_phone,
        "contact_phone_display": contact_phone_display,
        "social_links": social_links,
        "site_name": getattr(settings, "SITE_NAME", "Mokawa Group"),
        "site_url": site_url,
        "canonical_url": request.build_absolute_uri(request.path),
        "default_og_image": og_image,
    }
