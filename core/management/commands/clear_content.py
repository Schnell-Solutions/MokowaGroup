from django.core.management.base import BaseCommand
from django.db import transaction

from core import models


CONTENT_MODELS = [
    models.GuestInquiry,
    models.OwnerInquiry,
    models.CaseStudy,
    models.Article,
    models.PropertyGalleryImage,
    models.Property,
    models.PropertyCategory,
    models.TeamMember,
    models.ProofStat,
    models.Testimonial,
    models.FAQ,
    models.ComparisonRow,
    models.RoadmapStep,
]


class Command(BaseCommand):
    help = "Remove all CMS content so empty states can be reviewed. Inquiries are cleared too."

    @transaction.atomic
    def handle(self, *args, **options):
        for model in CONTENT_MODELS:
            deleted, _ = model.objects.all().delete()
            self.stdout.write(f"Cleared {model.__name__}: {deleted}")
        self.stdout.write(self.style.SUCCESS("All content cleared."))
