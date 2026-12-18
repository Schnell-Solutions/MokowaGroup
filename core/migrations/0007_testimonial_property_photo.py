from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0006_imagefield_webp_uploads"),
    ]

    operations = [
        migrations.AddField(
            model_name="testimonial",
            name="photo",
            field=models.ImageField(
                blank=True,
                help_text="Optional owner photo. JPG/PNG is stored as WebP automatically.",
                upload_to="testimonials/",
            ),
        ),
        migrations.AddField(
            model_name="testimonial",
            name="related_property",
            field=models.ForeignKey(
                blank=True,
                help_text="Property shown beside this quote on the home page.",
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="testimonials",
                to="core.property",
                verbose_name="property",
            ),
        ),
    ]
