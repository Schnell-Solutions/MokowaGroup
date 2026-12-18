from django.contrib import admin, messages
from django.utils.html import format_html

from . import admin_forms, models


admin.site.site_header = "Mokawa Group"
admin.site.site_title = "Mokawa Admin"
admin.site.index_title = "Content & inquiries"


class PublishedListFilter(admin.SimpleListFilter):
    title = "visibility"
    parameter_name = "visibility"

    def lookups(self, request, model_admin):
        return (
            ("published", "Published"),
            ("draft", "Hidden / draft"),
        )

    def queryset(self, request, queryset):
        if self.value() == "published":
            return queryset.filter(is_published=True)
        if self.value() == "draft":
            return queryset.filter(is_published=False)
        return queryset


@admin.action(description="Publish selected")
def publish_selected(modeladmin, request, queryset):
    updated = queryset.update(is_published=True)
    modeladmin.message_user(request, f"Published {updated} item(s).", messages.SUCCESS)


@admin.action(description="Unpublish selected (hide on site)")
def unpublish_selected(modeladmin, request, queryset):
    updated = queryset.update(is_published=False)
    modeladmin.message_user(request, f"Unpublished {updated} item(s).", messages.SUCCESS)


@admin.action(description="Mark as in progress")
def mark_in_progress(modeladmin, request, queryset):
    updated = queryset.update(status="in_progress")
    modeladmin.message_user(request, f"Marked {updated} inquiry(ies) in progress.", messages.SUCCESS)


@admin.action(description="Mark as closed")
def mark_closed(modeladmin, request, queryset):
    updated = queryset.update(status="closed")
    modeladmin.message_user(request, f"Closed {updated} inquiry(ies).", messages.SUCCESS)


@admin.action(description="Mark as new")
def mark_new(modeladmin, request, queryset):
    updated = queryset.update(status="new")
    modeladmin.message_user(request, f"Reset {updated} inquiry(ies) to new.", messages.SUCCESS)


@admin.register(models.PropertyCategory)
class PropertyCategoryAdmin(admin.ModelAdmin):
    form = admin_forms.PropertyCategoryAdminForm
    list_display = ("label", "slug", "sort_order", "property_count")
    list_editable = ("sort_order",)
    list_display_links = ("label",)
    readonly_fields = ("slug",)
    ordering = ("sort_order", "label")
    search_fields = ("label", "slug")
    fields = ("label", "slug", "sort_order")

    @admin.display(description="Properties")
    def property_count(self, obj):
        return obj.properties.count()

    def has_delete_permission(self, request, obj=None):
        if obj is not None and obj.properties.exists():
            return False
        return super().has_delete_permission(request, obj)


class PropertyGalleryImageInline(admin.TabularInline):
    model = models.PropertyGalleryImage
    extra = 1
    fields = ("image", "sort_order")
    ordering = ("sort_order", "id")


@admin.register(models.Property)
class PropertyAdmin(admin.ModelAdmin):
    form = admin_forms.PropertyAdminForm
    list_display = (
        "name",
        "nav_label",
        "category",
        "location_short",
        "is_published",
        "sort_order",
    )
    list_editable = ("is_published", "sort_order")
    list_display_links = ("name",)
    list_filter = (PublishedListFilter, "category")
    search_fields = ("name", "nav_label", "location", "slug", "keys")
    ordering = ("sort_order", "name")
    autocomplete_fields = ("category",)
    actions = (publish_selected, unpublish_selected)
    save_on_top = True
    readonly_fields = ("slug", "created_at", "updated_at")
    inlines = (PropertyGalleryImageInline,)

    fieldsets = (
        (
            "Listing",
            {
                "description": "Core details shown on portfolio cards, nav, and property pages. Slug is generated from the name.",
                "fields": (
                    "name",
                    "nav_label",
                    "slug",
                    "category",
                    "category_label",
                    "location",
                    "location_short",
                    "keys",
                    "meta",
                    "summary",
                    "proof",
                    "is_published",
                    "sort_order",
                ),
            },
        ),
        (
            "Imagery",
            {
                "description": (
                    "Upload the hero image here. Add gallery shots in the Gallery images "
                    "section below. New uploads are converted to WebP automatically."
                ),
                "fields": ("image",),
            },
        ),
        (
            "Guest story",
            {
                "fields": ("facts", "guest_narrative", "guest_points"),
            },
        ),
        (
            "Operations & stay details",
            {
                "fields": (
                    "ops_highlight",
                    "accommodations",
                    "facilities",
                    "directions",
                    "reservations_email",
                ),
            },
        ),
        (
            "Map",
            {
                "description": "Both coordinates required for the OpenStreetMap embed. Leave blank to hide the map.",
                "fields": ("latitude", "longitude"),
            },
        ),
        (
            "System",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )

    def save_model(self, request, obj, form, change):
        if not obj.category_label and obj.category_id:
            obj.category_label = obj.category.label
        if not obj.nav_label:
            obj.nav_label = obj.name
        super().save_model(request, obj, form, change)


@admin.register(models.Article)
class ArticleAdmin(admin.ModelAdmin):
    form = admin_forms.ArticleAdminForm
    list_display = ("title", "category", "author", "published_at", "is_published", "sort_order")
    list_editable = ("is_published", "sort_order")
    list_display_links = ("title",)
    list_filter = (PublishedListFilter, "category")
    search_fields = ("title", "slug", "author", "summary")
    date_hierarchy = "published_at"
    ordering = ("-published_at", "sort_order")
    actions = (publish_selected, unpublish_selected)
    save_on_top = True
    readonly_fields = ("slug", "created_at", "updated_at")

    fieldsets = (
        (
            "Article",
            {
                "description": "Briefs appear on Insights. Slug is generated from the title. Unpublished items stay hidden on the site.",
                "fields": (
                    "title",
                    "slug",
                    "category",
                    "summary",
                    "body",
                    "image",
                    "author",
                    "author_role",
                    "read_time",
                    "published_at",
                    "is_published",
                    "sort_order",
                ),
            },
        ),
        (
            "System",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )


@admin.register(models.CaseStudy)
class CaseStudyAdmin(admin.ModelAdmin):
    form = admin_forms.CaseStudyAdminForm
    list_display = (
        "title",
        "property_name",
        "published_at",
        "is_featured",
        "is_published",
        "sort_order",
    )
    list_editable = ("is_featured", "is_published", "sort_order")
    list_display_links = ("title",)
    list_filter = (PublishedListFilter, "is_featured")
    search_fields = ("title", "slug", "property_name", "location")
    autocomplete_fields = ("property_ref",)
    date_hierarchy = "published_at"
    ordering = ("-published_at", "sort_order")
    actions = (publish_selected, unpublish_selected)
    save_on_top = True
    readonly_fields = ("slug", "created_at", "updated_at")

    fieldsets = (
        (
            "Case study",
            {
                "description": (
                    "Featured case study leads the Insights page. "
                    "Slug is generated from the title. "
                    "Saving with Featured checked will unfeature any other case study."
                ),
                "fields": (
                    "title",
                    "slug",
                    "summary",
                    "location",
                    "property_ref",
                    "property_name",
                    "period",
                    "published_at",
                    "author",
                    "author_role",
                    "image",
                    "is_featured",
                    "is_published",
                    "sort_order",
                ),
            },
        ),
        (
            "Narrative",
            {
                "fields": ("asset_profile", "challenge", "intervention", "outcomes"),
            },
        ),
        (
            "System",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )

    def save_model(self, request, obj, form, change):
        if obj.property_ref_id and not obj.property_name:
            obj.property_name = obj.property_ref.name
        super().save_model(request, obj, form, change)
        if obj.is_featured:
            cleared = (
                models.CaseStudy.objects.filter(is_featured=True)
                .exclude(pk=obj.pk)
                .update(is_featured=False)
            )
            if cleared:
                self.message_user(
                    request,
                    f"Featured flag cleared on {cleared} other case study(ies).",
                    messages.INFO,
                )


@admin.register(models.TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    form = admin_forms.TeamMemberAdminForm
    list_display = ("name", "role", "is_published", "sort_order")
    list_editable = ("is_published", "sort_order")
    list_display_links = ("name",)
    list_filter = (PublishedListFilter,)
    search_fields = ("name", "role")
    ordering = ("sort_order", "name")
    actions = (publish_selected, unpublish_selected)
    save_on_top = True
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (
            "Team member",
            {
                "description": "Shown on the About page. Use initials as a photo fallback.",
                "fields": (
                    "name",
                    "initials",
                    "role",
                    "bio",
                    "photo",
                    "photo_alt",
                    "social_links",
                    "is_published",
                    "sort_order",
                ),
            },
        ),
        (
            "System",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )

    def save_model(self, request, obj, form, change):
        if not obj.initials and obj.name:
            parts = [part for part in obj.name.split() if part]
            obj.initials = "".join(part[0] for part in parts[:2]).upper()
        if not obj.photo_alt and obj.name:
            obj.photo_alt = obj.name
        super().save_model(request, obj, form, change)


@admin.register(models.ProofStat)
class ProofStatAdmin(admin.ModelAdmin):
    form = admin_forms.ProofStatAdminForm
    list_display = ("value", "label", "is_published", "sort_order")
    list_editable = ("value", "is_published", "sort_order")
    list_display_links = ("label",)
    list_filter = (PublishedListFilter,)
    ordering = ("sort_order", "id")
    actions = (publish_selected, unpublish_selected)
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (
            None,
            {
                "description": "Proof strip on the About page. Keep values short.",
                "fields": ("value", "label", "is_published", "sort_order"),
            },
        ),
        (
            "System",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )


@admin.register(models.Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    form = admin_forms.TestimonialAdminForm
    list_display = ("name", "role", "related_property", "is_published", "sort_order")
    list_editable = ("is_published", "sort_order")
    list_display_links = ("name",)
    list_filter = (PublishedListFilter,)
    search_fields = ("name", "role", "quote")
    ordering = ("sort_order", "id")
    actions = (publish_selected, unpublish_selected)
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (
            None,
            {
                "description": "Owner quotes on the home page “What owners say” section.",
                "fields": ("quote", "name", "role", "photo", "related_property", "is_published", "sort_order"),
            },
        ),
        (
            "System",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )


@admin.register(models.FAQ)
class FAQAdmin(admin.ModelAdmin):
    form = admin_forms.FAQAdminForm
    list_display = ("question", "is_published", "sort_order")
    list_editable = ("is_published", "sort_order")
    list_display_links = ("question",)
    list_filter = (PublishedListFilter,)
    search_fields = ("question", "answer")
    ordering = ("sort_order", "id")
    actions = (publish_selected, unpublish_selected)
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (
            None,
            {
                "description": "Home page Q&A accordion for owners.",
                "fields": ("question", "answer", "is_published", "sort_order"),
            },
        ),
        (
            "System",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )


@admin.register(models.ComparisonRow)
class ComparisonRowAdmin(admin.ModelAdmin):
    form = admin_forms.ComparisonRowAdminForm
    list_display = ("criteria", "lease", "management", "sort_order")
    list_editable = ("sort_order",)
    list_display_links = ("criteria",)
    ordering = ("sort_order", "id")
    search_fields = ("criteria", "lease", "management")
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (
            None,
            {
                "description": "One row in the Solutions lease vs management table.",
                "fields": ("criteria", "lease", "management", "sort_order"),
            },
        ),
        (
            "System",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )


@admin.register(models.RoadmapStep)
class RoadmapStepAdmin(admin.ModelAdmin):
    form = admin_forms.RoadmapStepAdminForm
    list_display = ("title", "copy_preview", "sort_order")
    list_editable = ("sort_order",)
    list_display_links = ("title",)
    ordering = ("sort_order", "id")
    search_fields = ("title", "copy")
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (
            None,
            {
                "description": "Onboarding steps on the Solutions page (numbered automatically).",
                "fields": ("title", "copy", "sort_order"),
            },
        ),
        (
            "System",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )

    @admin.display(description="Copy")
    def copy_preview(self, obj):
        text = obj.copy or ""
        return text if len(text) <= 80 else f"{text[:77]}…"


class InquiryAdminMixin:
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    readonly_fields = (
        "full_name",
        "email",
        "phone",
        "created_at",
        "updated_at",
    )
    actions = (mark_new, mark_in_progress, mark_closed)
    save_on_top = True

    @admin.display(description="Email")
    def email_link(self, obj):
        return format_html('<a href="mailto:{}">{}</a>', obj.email, obj.email)

    def has_add_permission(self, request):
        return False


@admin.register(models.OwnerInquiry)
class OwnerInquiryAdmin(InquiryAdminMixin, admin.ModelAdmin):
    form = admin_forms.OwnerInquiryAdminForm
    list_display = (
        "full_name",
        "property_name",
        "interest",
        "status",
        "email_link",
        "created_at",
    )
    list_filter = ("status", "interest")
    search_fields = ("full_name", "email", "property_name", "phone", "note")
    readonly_fields = InquiryAdminMixin.readonly_fields + (
        "property_name",
        "room_count",
        "interest",
        "note",
    )

    fieldsets = (
        (
            "Workflow",
            {
                "description": "Update status as you follow up. Submission details stay locked.",
                "fields": ("status",),
            },
        ),
        (
            "Submission",
            {
                "fields": (
                    "full_name",
                    "email",
                    "phone",
                    "property_name",
                    "room_count",
                    "interest",
                    "note",
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )


@admin.register(models.GuestInquiry)
class GuestInquiryAdmin(InquiryAdminMixin, admin.ModelAdmin):
    form = admin_forms.GuestInquiryAdminForm
    list_display = (
        "full_name",
        "property_interest",
        "inquiry_type",
        "status",
        "email_link",
        "created_at",
    )
    list_filter = ("status", "inquiry_type")
    search_fields = ("full_name", "email", "property_interest", "phone", "message")
    readonly_fields = InquiryAdminMixin.readonly_fields + (
        "property_interest",
        "inquiry_type",
        "check_in",
        "check_out",
        "guest_count",
        "message",
    )

    fieldsets = (
        (
            "Workflow",
            {
                "description": "Update status as you follow up. Submission details stay locked.",
                "fields": ("status",),
            },
        ),
        (
            "Submission",
            {
                "fields": (
                    "full_name",
                    "email",
                    "phone",
                    "property_interest",
                    "inquiry_type",
                    "check_in",
                    "check_out",
                    "guest_count",
                    "message",
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )


# Keep the admin index in a practical editorial order.
_MODEL_ORDER = [
    "Property",
    "PropertyCategory",
    "Article",
    "CaseStudy",
    "TeamMember",
    "ProofStat",
    "Testimonial",
    "FAQ",
    "ComparisonRow",
    "RoadmapStep",
    "OwnerInquiry",
    "GuestInquiry",
]
_original_get_app_list = admin.site.get_app_list


def _get_app_list(request, app_label=None):
    app_list = _original_get_app_list(request, app_label)
    for app in app_list:
        if app.get("app_label") != "core":
            continue
        order = {name: index for index, name in enumerate(_MODEL_ORDER)}
        app["models"].sort(key=lambda m: order.get(m["object_name"], 99))
    return app_list


admin.site.get_app_list = _get_app_list
