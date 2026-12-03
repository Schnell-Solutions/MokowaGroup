from django.conf import settings
from django.templatetags.static import static

from .models import Property


def site_nav(request):
    site_url = getattr(settings, "SITE_URL", "").rstrip("/")
    default_og = getattr(settings, "DEFAULT_OG_IMAGE", "images/properties/hero-coastal.webp")
    og_image_path = static(default_og)
    if site_url:
        og_image = f"{site_url}{og_image_path}"
    else:
        og_image = request.build_absolute_uri(og_image_path)

    return {
        "nav_properties": Property.objects.filter(is_published=True).select_related(
            "category"
        ),
        "partnerships_email": settings.PARTNERSHIPS_EMAIL,
        "reservations_email": settings.RESERVATIONS_EMAIL,
        "site_name": getattr(settings, "SITE_NAME", "Mokawa Group"),
        "site_url": site_url,
        "canonical_url": request.build_absolute_uri(request.path),
        "default_og_image": og_image,
    }
