from django.conf import settings
from django.http import HttpResponse


class SecurityHeadersMiddleware:
    """Extra browser hardening headers not covered by Django's SecurityMiddleware."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("Referrer-Policy", getattr(settings, "SECURE_REFERRER_POLICY", "same-origin"))
        response.setdefault(
            "Permissions-Policy",
            "camera=(), microphone=(), geolocation=(), payment=(), usb=()",
        )
        response.setdefault("X-Content-Type-Options", "nosniff")
        response.setdefault("X-Frame-Options", getattr(settings, "X_FRAME_OPTIONS", "DENY"))
        if not settings.DEBUG:
            response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        return response


class AdminLoginRateLimitMiddleware:
    """Throttle POST /admin/login/ to slow credential stuffing."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (
            request.method == "POST"
            and request.path.rstrip("/").endswith("/admin/login")
        ):
            from .ratelimit import client_ip, is_rate_limited

            ip = client_ip(request)
            limited = is_rate_limited(
                namespace="admin-login",
                value=ip,
                limit=getattr(settings, "ADMIN_LOGIN_RATE_LIMIT", 10),
                window_seconds=getattr(settings, "ADMIN_LOGIN_RATE_WINDOW", 600),
            )
            if limited:
                return HttpResponse(
                    "Too many login attempts. Please wait and try again.",
                    status=429,
                    content_type="text/plain; charset=utf-8",
                )
        return self.get_response(request)
