from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from wagtail import blocks
from wagtail.admin.panels import FieldPanel, FieldRowPanel, MultiFieldPanel, ObjectList, TabbedInterface
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.fields import StreamField
from wagtail.images.models import AbstractImage
from wagtail.images.blocks import ImageChooserBlock
from wagtail.models import Orderable

from home.panels import PrayersInlinePanel
from .prayers import PrayerSettings

DEFAULT_PRAYERS = ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"]


class PrayerDisplay(PrayerSettings, Orderable):
    setting = ParentalKey("home.DisplaySettings", on_delete=models.CASCADE, related_name="prayers")


@register_setting(icon="desktop")
class DisplaySettings(BaseSiteSetting, ClusterableModel):
    """Everything that controls the /prayer-times/ screen (theme, prayers, ads, fonts)."""

    template_choice = models.PositiveSmallIntegerField(
        default=1, verbose_name="Screen style",
        choices=[(i, f"Style {i}") for i in range(1, 7)],
    )
    show_athan_popup = models.BooleanField(default=True, verbose_name="Show athan pop-up", help_text="Show a full-screen message when the athan time arrives.")
    show_iqama_popup = models.BooleanField(default=True, verbose_name="Show iqama pop-up", help_text="Show a full-screen message when the iqama time arrives.")
    show_jumaa_times = models.BooleanField(default=True, verbose_name="Show Jumu'ah times", help_text="Show the Jumu'ah times on the screen.")
    show_ampm = models.BooleanField(default=False, verbose_name="Use 12-hour clock", help_text="Untick for the 24-hour clock.")
    show_ampm_label = models.BooleanField(default=True, verbose_name="Show AM/PM", help_text="Only applies to the 12-hour clock.")

    slideshow = StreamField([("image", ImageChooserBlock())], blank=True, use_json_field=True, verbose_name="Slideshow images", help_text="Photos or announcements shown on the screen. Upload them under Images first.")
    slideshow_speed = models.IntegerField(default=5, verbose_name="Seconds per slide", help_text="How long each slideshow image is shown.")
    ticker = StreamField([("text", blocks.TextBlock())], blank=True, use_json_field=True, verbose_name="Scrolling messages", help_text="Messages that scroll along the bottom of the screen. Leave empty to hide the ticker.")
    ticker_speed = models.IntegerField(default=50, verbose_name="Scroll speed", help_text="Higher is faster.")

    font_multiplier_labels = models.FloatField(default=1.0, verbose_name="Prayer names size", help_text="1 = normal, 2 = twice as big (max 10).", validators=[MinValueValidator(1.0), MaxValueValidator(10.0)])
    font_multiplier_headers = models.FloatField(default=1.0, verbose_name="Headings size", help_text="1 = normal, 2 = twice as big (max 10).", validators=[MinValueValidator(1.0), MaxValueValidator(10.0)])
    font_multiplier_time_values = models.FloatField(default=1.0, verbose_name="Prayer times size", help_text="1 = normal, 2 = twice as big (max 10).", validators=[MinValueValidator(1.0), MaxValueValidator(10.0)])
    font_multiplier_footers = models.FloatField(default=1.0, verbose_name="Footer size", help_text="1 = normal, 2 = twice as big (max 10).", validators=[MinValueValidator(1.0), MaxValueValidator(10.0)])
    font_multiplier_ticker = models.FloatField(default=1.0, verbose_name="Scrolling message size", help_text="1 = normal, 2 = twice as big (max 10).", validators=[MinValueValidator(1.0), MaxValueValidator(10.0)])

    edit_handler = TabbedInterface([
        ObjectList([
            FieldPanel("template_choice"),
            FieldRowPanel([
                FieldPanel("show_ampm"),
                FieldPanel("show_ampm_label"),
                FieldPanel("show_jumaa_times"),
            ], heading="Clock and Jumu'ah"),
            FieldRowPanel([
                FieldPanel("show_athan_popup"),
                FieldPanel("show_iqama_popup"),
            ], heading="Pop-ups"),
        ], heading="Style & Clock"),
        ObjectList([
            PrayersInlinePanel("prayers", min_num=1, allow_delete=False),
        ], heading="Prayers"),
        ObjectList([
            FieldRowPanel([FieldPanel("slideshow_speed"), FieldPanel("ticker_speed")]),
            FieldPanel("slideshow"),
            FieldPanel("ticker"),
        ], heading="Slideshow & Messages"),
        ObjectList([
            FieldPanel("font_multiplier_labels"),
            FieldPanel("font_multiplier_headers"),
            FieldPanel("font_multiplier_time_values"),
            FieldPanel("font_multiplier_footers"),
            FieldPanel("font_multiplier_ticker"),
        ], heading="Text Sizes"),
    ])

    class Meta:
        verbose_name = "Screen Display"
        verbose_name_plural = "Screen Display"

    @property
    def title(self):
        return "Prayer Times"

    @staticmethod
    def _stream_image_ids(stream):
        """Ids of every image chosen anywhere inside a StreamField value."""
        ids = set()
        for model, object_id, _model_path, _content_path in stream.stream_block.extract_references(stream):
            if issubclass(model, AbstractImage):
                ids.add(int(object_id))
        return ids

    def _image_is_used_elsewhere(self, image_id):
        from .home_page import HomeSettings
        from .settings import MosqueSettings

        if MosqueSettings.objects.filter(logo_id=image_id).exists():
            return True
        for home in HomeSettings.objects.all():
            if image_id in self._stream_image_ids(home.body):
                return True
        for display in type(self).objects.all():  # this one is already saved with the new slideshow
            if image_id in self._stream_image_ids(display.slideshow):
                return True
        return False

    def _delete_removed_slideshow_images(self, old_ids):
        """Free storage: a photo taken out of the slideshow is deleted unless used elsewhere."""
        from wagtail.images import get_image_model

        image_model = get_image_model()
        for image_id in old_ids - self._stream_image_ids(self.slideshow):
            if self._image_is_used_elsewhere(image_id):
                continue
            image = image_model.objects.filter(pk=image_id).first()
            if image is not None:
                image.delete()  # wagtail removes the file and renditions on delete

    def save(self, *args, **kwargs):
        old_ids = set()
        if self.pk:
            old = type(self).objects.filter(pk=self.pk).first()
            if old is not None:
                old_ids = self._stream_image_ids(old.slideshow)
        super().save(*args, **kwargs)
        if old_ids:
            self._delete_removed_slideshow_images(old_ids)
        if not self.prayers.exists():
            for order, name in enumerate(DEFAULT_PRAYERS):
                PrayerDisplay.objects.create(
                    setting=self, name=name, label=name, sort_order=order,
                    athan_label="Athan", iqama_label="Iqama",
                )
