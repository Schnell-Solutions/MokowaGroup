from datetime import date
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction

from core import models
from core.insights_data import ARTICLES, FEATURED_CASE_STUDY
from core.portfolio_data import CATEGORIES, PROPERTIES


def attach_static_image(instance, field_name, static_rel):
    """
    Copy a file from static/ into media for seed data.

    Does not convert to WebP — only admin uploads are converted.
    """
    if not static_rel:
        return
    src = Path(settings.BASE_DIR) / "static" / static_rel
    if not src.is_file():
        return
    with src.open("rb") as handle:
        getattr(instance, field_name).save(src.name, File(handle), save=False)


def needs_media_file(instance, field_name):
    field = getattr(instance, field_name)
    if not field:
        return True
    try:
        return not field.storage.exists(field.name)
    except Exception:
        return True


TEAM_SEED = [
    {
        "name": "Martin Muriithi Wanyiri",
        "initials": "MM",
        "role": "CEO & Founder",
        "bio": (
            "Visionary leader with extensive experience in hospitality management and "
            "strategic property development. Martin founded Mokawa Group with the mission "
            "to transform underutilized hospitality assets across Kenya into thriving destinations."
        ),
        "photo": "images/team/martin-founder.webp",
        "photo_alt": "Martin Muriithi Wanyiri, CEO and Founder of Mokawa Group",
        "social_links": [
            {"network": "linkedin", "url": "#", "label": "Martin Muriithi Wanyiri on LinkedIn"},
            {"network": "facebook", "url": "#", "label": "Martin Muriithi Wanyiri on Facebook"},
            {"network": "instagram", "url": "#", "label": "Martin Muriithi Wanyiri on Instagram"},
        ],
        "sort_order": 1,
    },
    {
        "name": "Mary Wanjiku",
        "initials": "MW",
        "role": "Head of Operations",
        "bio": (
            "Operations expert ensuring exceptional guest experiences across all Mokawa properties. "
            "Mary oversees daily operations, staff training, and quality standards implementation."
        ),
        "photo": "images/team/wanjiku-founder.webp",
        "photo_alt": "Mary Wanjiku, Head of Operations at Mokawa Group",
        "social_links": [
            {"network": "linkedin", "url": "#", "label": "Mary Wanjiku on LinkedIn"},
            {"network": "facebook", "url": "#", "label": "Mary Wanjiku on Facebook"},
            {"network": "instagram", "url": "#", "label": "Mary Wanjiku on Instagram"},
        ],
        "sort_order": 2,
    },
]

FAQ_SEED = [
    {
        "question": "Do you buy hotels, or only run them?",
        "answer": (
            "We operate. Master lease, management, or a focused turnaround—"
            "depending on how much risk you want to keep. If buying ever makes "
            "sense later, that is a separate conversation."
        ),
        "sort_order": 1,
    },
    {
        "question": "What is the difference between a master lease and management?",
        "answer": (
            "Under a master lease you get agreed rent on a set schedule and we "
            "carry the operating risk. Under management you keep the books and "
            "the upside; we run the day to day and answer for the result."
        ),
        "sort_order": 2,
    },
    {
        "question": "How long before we see the property move?",
        "answer": (
            "Early wins show up in the first ninety days—pricing, staffing, and "
            "guest basics. Deeper cost and channel work usually settles over two "
            "to three quarters. We set that timeline with you up front."
        ),
        "sort_order": 3,
    },
    {
        "question": "What kind of properties do you take on?",
        "answer": (
            "Hotels, resorts, and serviced apartments across Kenya where the "
            "bones are sound and the owner wants a clear operating partner. We "
            "say no when the fit is wrong—better early than after a bad start."
        ),
        "sort_order": 4,
    },
    {
        "question": "Can guests book directly with Mokawa?",
        "answer": (
            "Yes. Each property has its own page, and Book a Stay goes to our "
            "guest desk. We still work with OTAs where they help fill rooms—we "
            "just do not lean on them as the only channel."
        ),
        "sort_order": 5,
    },
]

TESTIMONIAL_SEED = [
    {
        "name": "James Kariuki",
        "role": "Owner · Coastal boutique resort, Malindi",
        "quote": (
            "Rent lands on the date we agreed. I still get the monthly pack, "
            "but I am no longer chasing the manager for answers at midnight."
        ),
        "sort_order": 1,
    },
    {
        "name": "Amina Wanjiru",
        "role": "Owner · Serviced apartments, Nairobi",
        "quote": (
            "We kept ownership and the upside. Mokawa took the daily load—"
            "pricing, staffing, and the guest floor—so the property stopped drifting."
        ),
        "sort_order": 2,
    },
]

COMPARISON_SEED = [
    {
        "criteria": "Owner Income Structure",
        "lease": "Fixed guaranteed rent",
        "management": "Net operating profit (after management fees)",
    },
    {
        "criteria": "Operational & Payroll Risk",
        "lease": "Assumed 100% by Mokawa",
        "management": "Held by Property Owner (managed by Mokawa)",
    },
    {
        "criteria": "Upside Profit Participation",
        "lease": "Retained by Mokawa",
        "management": "Retained by Property Owner",
    },
    {
        "criteria": "Working Capital & Opex",
        "lease": "Funded by Mokawa",
        "management": "Funded by Property Owner",
    },
    {
        "criteria": "Fee Structure",
        "lease": "Fixed lease + optional revenue share",
        "management": "Base % of Gross Revenue + Incentive % of GOP",
    },
    {
        "criteria": "Best Suited For",
        "lease": "Passive landlords seeking predictable yield",
        "management": "Investors seeking maximum long-term asset upside",
    },
]

ROADMAP_SEED = [
    {
        "title": "Asset review",
        "copy": "We look at location, condition, current trading, and what you want from the building—under NDA.",
    },
    {
        "title": "Numbers and term sheet",
        "copy": "Lease or management scenarios, clear rent or fees, responsibilities, and reporting—written before anyone signs.",
    },
    {
        "title": "Contract and handover",
        "copy": "Legal close, inventory take-on, staff transition, and operational control transfer.",
    },
    {
        "title": "Live rooms and monthly packs",
        "copy": "Distribution live, standards on the floor, and monthly packs covering occupancy, rate, costs, and cash.",
    },
]

NAV_LABELS = {
    "silver-rock-boutique-resort": "Silver Rock",
    "paradise-farm-cottages": "Paradise Farm",
    "nairobi-urban-residences": "Urban Residences",
}


def parse_date(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(value)


class Command(BaseCommand):
    help = "Seed Mokawa content from the static data modules (properties, insights, team, solutions)."

    @transaction.atomic
    def handle(self, *args, **options):
        self._seed_categories()
        self._seed_properties()
        self._seed_articles()
        self._seed_case_study()
        self._seed_team()
        self._seed_proof_stats()
        self._seed_testimonials()
        self._seed_faqs()
        self._seed_solutions()
        self.stdout.write(self.style.SUCCESS("Content seeded successfully."))

    def _seed_categories(self):
        order = 0
        for cat in CATEGORIES:
            if cat["id"] == "all":
                continue
            order += 1
            models.PropertyCategory.objects.update_or_create(
                slug=cat["id"],
                defaults={"label": cat["label"], "sort_order": order},
            )

    def _seed_properties(self):
        for index, prop in enumerate(PROPERTIES, start=1):
            category = models.PropertyCategory.objects.get(slug=prop["category"])
            lat, lon = prop.get("coords") or (None, None)
            obj, _ = models.Property.objects.update_or_create(
                slug=prop["slug"],
                defaults={
                    "name": prop["name"],
                    "nav_label": NAV_LABELS.get(prop["slug"], prop["name"]),
                    "location": prop["location"],
                    "location_short": prop["location_short"],
                    "category": category,
                    "category_label": prop["category_label"],
                    "keys": prop["keys"],
                    "meta": prop.get("meta", ""),
                    "summary": prop["summary"],
                    "facts": prop.get("facts", []),
                    "guest_narrative": prop.get("guest_narrative", ""),
                    "guest_points": prop.get("guest_points", []),
                    "proof": prop.get("proof", ""),
                    "ops_highlight": prop.get("ops_highlight", ""),
                    "accommodations": prop.get("accommodations", []),
                    "facilities": prop.get("facilities", []),
                    "directions": prop.get("directions", ""),
                    "latitude": lat,
                    "longitude": lon,
                    "reservations_email": prop.get("reservations_email", ""),
                    "is_published": True,
                    "sort_order": index,
                },
            )
            if prop.get("image"):
                attach_static_image(obj, "image", prop["image"])
                obj.save()

            obj.gallery_images.all().delete()
            for order, path in enumerate(prop.get("gallery", []), start=1):
                gallery_item = models.PropertyGalleryImage(
                    property=obj,
                    sort_order=order,
                )
                attach_static_image(gallery_item, "image", path)
                if gallery_item.image:
                    gallery_item.save()

    def _seed_articles(self):
        for index, article in enumerate(ARTICLES, start=1):
            obj, _ = models.Article.objects.update_or_create(
                slug=article["slug"],
                defaults={
                    "title": article["title"],
                    "category": article["category"],
                    "summary": article["summary"],
                    "body": article.get("body", []),
                    "author": article["author"],
                    "author_role": article.get("author_role", ""),
                    "read_time": article.get("read_time", ""),
                    "published_at": parse_date(article["published_at"]),
                    "is_published": True,
                    "sort_order": index,
                },
            )
            if article.get("image"):
                attach_static_image(obj, "image", article["image"])
                obj.save()

    def _seed_case_study(self):
        data = FEATURED_CASE_STUDY
        property_ref = models.Property.objects.filter(name=data["property_name"]).first()
        obj, _ = models.CaseStudy.objects.update_or_create(
            slug=data["slug"],
            defaults={
                "title": data["title"],
                "summary": data["summary"],
                "location": data["location"],
                "property_ref": property_ref,
                "property_name": data["property_name"],
                "period": data["period"],
                "published_at": parse_date(data["published_at"]),
                "author": data["author"],
                "author_role": data.get("author_role", ""),
                "asset_profile": data["asset_profile"],
                "challenge": data["challenge"],
                "intervention": data["intervention"],
                "outcomes": data.get("outcomes", []),
                "is_featured": True,
                "is_published": True,
                "sort_order": 1,
            },
        )
        if data.get("image"):
            attach_static_image(obj, "image", data["image"])
            obj.save()

    def _seed_team(self):
        for member in TEAM_SEED:
            obj, _ = models.TeamMember.objects.update_or_create(
                name=member["name"],
                defaults={
                    "initials": member["initials"],
                    "role": member["role"],
                    "bio": member["bio"],
                    "photo_alt": member["photo_alt"],
                    "social_links": member["social_links"],
                    "is_published": True,
                    "sort_order": member["sort_order"],
                },
            )
            if member.get("photo"):
                # Always refresh team photos from seed so new headshots apply.
                attach_static_image(obj, "photo", member["photo"])
                obj.save()

    def _seed_proof_stats(self):
        property_count = models.Property.objects.filter(is_published=True).count()
        stats = [
            {"value": str(property_count or 3), "label": "Properties managed across Kenya", "sort_order": 1},
            {"value": "54", "label": "Keys and cottages in the portfolio", "sort_order": 2},
            {"value": "5", "label": "Years in leasing and on-site management", "sort_order": 3},
        ]
        for stat in stats:
            models.ProofStat.objects.update_or_create(
                label=stat["label"],
                defaults={
                    "value": stat["value"],
                    "is_published": True,
                    "sort_order": stat["sort_order"],
                },
            )

    def _seed_testimonials(self):
        for item in TESTIMONIAL_SEED:
            models.Testimonial.objects.update_or_create(
                name=item["name"],
                defaults={
                    "quote": item["quote"],
                    "role": item["role"],
                    "is_published": True,
                    "sort_order": item["sort_order"],
                },
            )

    def _seed_faqs(self):
        for item in FAQ_SEED:
            models.FAQ.objects.update_or_create(
                question=item["question"],
                defaults={
                    "answer": item["answer"],
                    "is_published": True,
                    "sort_order": item["sort_order"],
                },
            )

    def _seed_solutions(self):
        for index, row in enumerate(COMPARISON_SEED, start=1):
            models.ComparisonRow.objects.update_or_create(
                criteria=row["criteria"],
                defaults={
                    "lease": row["lease"],
                    "management": row["management"],
                    "sort_order": index,
                },
            )
        for index, step in enumerate(ROADMAP_SEED, start=1):
            models.RoadmapStep.objects.update_or_create(
                title=step["title"],
                defaults={
                    "copy": step["copy"],
                    "sort_order": index,
                },
            )
