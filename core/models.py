from django.db import models
from django.utils import timezone

from .imaging import ensure_webp_upload
from .utils import assign_unique_slug


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class WebPImageModel(models.Model):
    """Convert ImageField uploads to WebP on save; leave existing files alone."""

    webp_image_fields: tuple[str, ...] = ()

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        for field_name in self.webp_image_fields:
            setattr(self, field_name, ensure_webp_upload(getattr(self, field_name)))
        super().save(*args, **kwargs)


class PropertyCategory(TimeStampedModel):
    slug = models.SlugField(unique=True, blank=True)
    label = models.CharField(max_length=120)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "label"]
        verbose_name_plural = "property categories"

    def __str__(self):
        return self.label

    def save(self, *args, **kwargs):
        assign_unique_slug(self, self.label)
        super().save(*args, **kwargs)


class Property(WebPImageModel, TimeStampedModel):
    webp_image_fields = ("image",)

    slug = models.SlugField(unique=True, blank=True)
    name = models.CharField(max_length=200)
    nav_label = models.CharField(
        max_length=80,
        blank=True,
        help_text="Short name for nav/footer. Falls back to name if blank.",
    )
    location = models.CharField(max_length=200)
    location_short = models.CharField(max_length=120)
    category = models.ForeignKey(
        PropertyCategory,
        on_delete=models.PROTECT,
        related_name="properties",
    )
    category_label = models.CharField(max_length=120)
    keys = models.CharField(max_length=80)
    meta = models.CharField(max_length=200, blank=True)
    summary = models.TextField()
    image = models.ImageField(
        upload_to="properties/",
        blank=True,
        help_text="Upload a JPG/PNG; it is stored as WebP automatically.",
    )
    facts = models.JSONField(default=list, blank=True)
    guest_narrative = models.TextField(blank=True)
    guest_points = models.JSONField(default=list, blank=True)
    proof = models.CharField(max_length=300, blank=True)
    ops_highlight = models.TextField(blank=True)
    accommodations = models.JSONField(default=list, blank=True)
    facilities = models.JSONField(default=list, blank=True)
    directions = models.TextField(blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    reservations_email = models.EmailField(blank=True)
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name_plural = "properties"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        assign_unique_slug(self, self.name)
        super().save(*args, **kwargs)

    @property
    def short_name(self):
        return self.nav_label or self.name

    @property
    def coords(self):
        if self.latitude is None or self.longitude is None:
            return None
        return (self.latitude, self.longitude)

    @property
    def category_slug(self):
        return self.category.slug


class Article(WebPImageModel, TimeStampedModel):
    webp_image_fields = ("image",)

    slug = models.SlugField(unique=True, blank=True)
    title = models.CharField(max_length=255)
    category = models.CharField(max_length=120)
    summary = models.TextField()
    body = models.JSONField(default=list, blank=True)
    image = models.ImageField(
        upload_to="articles/",
        blank=True,
        help_text="Upload a JPG/PNG; it is stored as WebP automatically.",
    )
    author = models.CharField(max_length=120)
    author_role = models.CharField(max_length=120, blank=True)
    read_time = models.CharField(max_length=40, blank=True)
    published_at = models.DateField(default=timezone.localdate)
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-published_at", "sort_order", "title"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        assign_unique_slug(
            self,
            self.title,
            extra_querysets=[CaseStudy.objects.all()],
        )
        super().save(*args, **kwargs)

    @property
    def kind(self):
        return "article"

    @property
    def published_label(self):
        return f"{self.published_at.day} {self.published_at.strftime('%b %Y')}"


class CaseStudy(WebPImageModel, TimeStampedModel):
    webp_image_fields = ("image",)

    slug = models.SlugField(unique=True, blank=True)
    title = models.CharField(max_length=255)
    summary = models.TextField()
    location = models.CharField(max_length=200)
    property_ref = models.ForeignKey(
        Property,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="case_studies",
    )
    property_name = models.CharField(max_length=200)
    period = models.CharField(max_length=120)
    published_at = models.DateField(default=timezone.localdate)
    author = models.CharField(max_length=120)
    author_role = models.CharField(max_length=120, blank=True)
    image = models.ImageField(
        upload_to="case_studies/",
        blank=True,
        help_text="Upload a JPG/PNG; it is stored as WebP automatically.",
    )
    asset_profile = models.TextField()
    challenge = models.TextField()
    intervention = models.TextField()
    outcomes = models.JSONField(default=list, blank=True)
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-published_at", "sort_order", "title"]
        verbose_name_plural = "case studies"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        assign_unique_slug(
            self,
            self.title,
            extra_querysets=[Article.objects.all()],
        )
        super().save(*args, **kwargs)

    @property
    def kind(self):
        return "case_study"

    @property
    def published_label(self):
        return f"{self.published_at.day} {self.published_at.strftime('%b %Y')}"


class PropertyGalleryImage(WebPImageModel, TimeStampedModel):
    webp_image_fields = ("image",)

    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name="gallery_images",
    )
    image = models.ImageField(
        upload_to="properties/gallery/",
        help_text="Upload a JPG/PNG; it is stored as WebP automatically.",
    )
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "gallery image"
        verbose_name_plural = "gallery images"

    def __str__(self):
        return f"{self.property.name} gallery #{self.pk or 'new'}"


class TeamMember(WebPImageModel, TimeStampedModel):
    webp_image_fields = ("photo",)

    name = models.CharField(max_length=160)
    initials = models.CharField(max_length=8)
    role = models.CharField(max_length=160)
    bio = models.TextField()
    photo = models.ImageField(
        upload_to="team/",
        blank=True,
        help_text="Upload a JPG/PNG; it is stored as WebP automatically.",
    )
    photo_alt = models.CharField(max_length=255, blank=True)
    social_links = models.JSONField(default=list, blank=True)
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class ProofStat(TimeStampedModel):
    value = models.CharField(max_length=40)
    label = models.CharField(max_length=200)
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return f"{self.value} — {self.label}"


class Testimonial(WebPImageModel, TimeStampedModel):
    webp_image_fields = ("photo",)

    quote = models.TextField()
    name = models.CharField(max_length=120)
    role = models.CharField(
        max_length=200,
        help_text="Shown under the name, e.g. Owner · Coastal boutique resort, Malindi",
    )
    photo = models.ImageField(
        upload_to="testimonials/",
        blank=True,
        help_text="Optional owner photo. JPG/PNG is stored as WebP automatically.",
    )
    related_property = models.ForeignKey(
        "Property",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="testimonials",
        verbose_name="property",
        help_text="Property shown beside this quote on the home page.",
    )
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return self.name

    @property
    def initials(self):
        parts = [part for part in self.name.split() if part]
        if not parts:
            return "?"
        if len(parts) == 1:
            return parts[0][:2].upper()
        return (parts[0][0] + parts[-1][0]).upper()


class FAQ(TimeStampedModel):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class ComparisonRow(TimeStampedModel):
    criteria = models.CharField(max_length=200)
    lease = models.CharField(max_length=300)
    management = models.CharField(max_length=300)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return self.criteria


class RoadmapStep(TimeStampedModel):
    title = models.CharField(max_length=160)
    copy = models.TextField()
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return self.title


class OwnerInquiry(TimeStampedModel):
    STATUS_NEW = "new"
    STATUS_CHOICES = [
        ("new", "New"),
        ("in_progress", "In progress"),
        ("closed", "Closed"),
    ]

    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    property_name = models.CharField(max_length=160)
    room_count = models.PositiveIntegerField(null=True, blank=True)
    interest = models.CharField(max_length=40)
    note = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "owner inquiries"

    def __str__(self):
        return f"{self.full_name} — {self.property_name}"


class GuestInquiry(TimeStampedModel):
    STATUS_NEW = "new"
    STATUS_CHOICES = [
        ("new", "New"),
        ("in_progress", "In progress"),
        ("closed", "Closed"),
    ]

    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    property_interest = models.CharField(max_length=160)
    inquiry_type = models.CharField(max_length=40)
    check_in = models.DateField(null=True, blank=True)
    check_out = models.DateField(null=True, blank=True)
    guest_count = models.PositiveIntegerField(null=True, blank=True)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "guest inquiries"

    def __str__(self):
        return f"{self.full_name} — {self.property_interest}"
