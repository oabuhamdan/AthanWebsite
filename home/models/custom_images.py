import datetime
import os

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone
from wagtail.images.models import AbstractImage, AbstractRendition, Image


class CustomImage(AbstractImage):
    expiry_days = models.IntegerField(
        default=30,
        validators=[MinValueValidator(1), MaxValueValidator(365)],
        help_text="How many days after upload this image stays on the screen (1 to 365). After that it is removed automatically."
    )

    admin_form_fields = ('file', 'expiry_days')

    @property
    def is_expired(self):
        if self.expiry_days == -1:  # legacy rows created when -1 meant "never expires"
            return False
        if self.created_at and self.expiry_days:
            expiry_date = self.created_at.date() + datetime.timedelta(days=self.expiry_days)
            return timezone.now().date() > expiry_date
        return False

    def full_clean(self, *args, **kwargs):
        # Only the file name is a valid title. Do not fall back to a placeholder here: the admin
        # uploader validates before the file is attached, and a placeholder would stick.
        if not self.title and self.file:
            self.title = os.path.basename(self.file.name)
        super().full_clean(*args, **kwargs)

    def save(self, *args, **kwargs):
        if not self.title and self.file:
            self.title = os.path.basename(self.file.name)
        if not self.title:
            self.title = "Uploaded Image"
        if self.expiry_days is None:
            self.expiry_days = 30
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()
        if not self.pk and CustomImage.objects.count() >= 20:
            raise ValidationError("Maximum of 20 images allowed.")

class CustomRendition(AbstractRendition):
    image = models.ForeignKey(CustomImage, on_delete=models.CASCADE, related_name='renditions')

    class Meta:
        unique_together = (
            ('image', 'filter_spec', 'focal_point_key'),
        )
