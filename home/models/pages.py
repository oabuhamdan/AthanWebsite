from django.core.validators import MaxValueValidator
from django.db import models
from wagtail import blocks
from wagtail.admin.panels import FieldPanel, FieldRowPanel
from wagtail.fields import StreamField
from wagtail.images.blocks import ImageChooserBlock
from wagtail.models import Page

from home.panels import PrayersInlinePanel
from .base import AbstractPrayerTimesPage


class PrayerTimesPage(AbstractPrayerTimesPage):
    parent_page_types = ['home.SiteRootPage']
    template_choice = models.PositiveSmallIntegerField(default=1, validators=[MaxValueValidator(10)])

    content_panels = Page.content_panels + [
        FieldRowPanel([
            FieldPanel('template_choice'),
            FieldPanel('show_jumaa_times'),
            FieldPanel('show_ampm'),
        ], heading="General Settings"),
        FieldRowPanel([
            FieldPanel('show_athan_popup'),
            FieldPanel('show_iqama_popup'),
        ], heading="Notification Settings"),
        PrayersInlinePanel(
            'prayers',
            min_num=1,
            allow_delete=False
        ),
    ]

    def get_template(self, request, *args, **kwargs):
        return f'style{self.template_choice}_times.html'


class SlideshowPage(AbstractPrayerTimesPage):
    parent_page_types = ['home.SiteRootPage']
    template_choice = models.PositiveSmallIntegerField(default=1, validators=[MaxValueValidator(10)])
    slideshow = StreamField([('image', ImageChooserBlock()), ], blank=True, use_json_field=True)
    slideshow_speed = models.IntegerField(default=5, help_text="Seconds per slide")
    ticker = StreamField([('text', blocks.TextBlock()), ], blank=True, use_json_field=True)
    ticker_speed = models.IntegerField(default=50, help_text="Pixels per second")

    content_panels = Page.content_panels + [
        FieldRowPanel([
            FieldPanel('template_choice'),
            FieldPanel('show_jumaa_times'),
            FieldPanel('show_ampm'),
        ], heading="General Settings"),
        FieldRowPanel([
            FieldPanel('show_athan_popup'),
            FieldPanel('show_iqama_popup'),
        ], heading="Notification Settings"),
        FieldRowPanel([
            FieldPanel('slideshow_speed'),
            FieldPanel('ticker_speed'),
        ], heading="Slideshow Settings"),
        FieldPanel('slideshow'),
        FieldPanel('ticker'),
        PrayersInlinePanel(
            'prayers',
            min_num=1,  # Minimum number of items
            allow_delete=False,
            classname="collapsible collapsed",
        ),
    ]

    def get_template(self, request, *args, **kwargs):
        return f'style{self.template_choice}_slide.html'

    def save(self, clean=True, user=None, log_action=False, **kwargs):
        # Delete removed slideshow images from storage
        if self.pk and clean:
            from wagtail.images import get_image_model
            image_model = get_image_model()
            old = type(self).objects.get(pk=self.pk)
            old_images = set(block.value.id for block in old.slideshow if block.value)
            new_images = set(block.value.id for block in self.slideshow)
            removed = old_images - new_images
            for img_id in removed:
                try:
                    img = image_model.objects.get(id=img_id)
                    img.delete()
                except image_model.DoesNotExist:
                    pass
        return super().save(clean, user, log_action, **kwargs)
