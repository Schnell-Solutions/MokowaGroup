from django.utils.text import slugify


def assign_unique_slug(instance, source, *, slug_field="slug", extra_querysets=None):
    """
    Set a unique slug on instance from source text.
    Only fills when the slug field is empty so existing URLs stay stable.
    """
    current = getattr(instance, slug_field, "") or ""
    if current.strip():
        return current

    base = slugify(source)[:180] or "item"
    candidate = base
    suffix = 2
    extra_querysets = extra_querysets or []

    while True:
        qs = instance.__class__.objects.filter(**{slug_field: candidate})
        if instance.pk:
            qs = qs.exclude(pk=instance.pk)
        taken = qs.exists()
        if not taken:
            for extra in extra_querysets:
                if extra.filter(**{slug_field: candidate}).exists():
                    taken = True
                    break
        if not taken:
            setattr(instance, slug_field, candidate)
            return candidate
        candidate = f"{base}-{suffix}"
        suffix += 1
