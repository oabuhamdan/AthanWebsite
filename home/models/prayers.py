from wagtail.admin.panels import FieldPanel, FieldRowPanel
from modelcluster.fields import ParentalKey
from wagtail.models import Orderable
from django.db import models


class PrayerSettings(models.Model):
    name = models.CharField()
    label = models.CharField()
    athan_label = models.CharField(default="Athan")
    iqama_label = models.CharField(default="Iqama")
    show = models.BooleanField(default=True)
    play_athan = models.BooleanField(default=True)
    play_iqama = models.BooleanField(default=True)
    next_prayer = models.BooleanField(default=True)

    panels = [
        FieldRowPanel([
            FieldPanel('name', classname="ui-helper-hidden", required_on_save=True),
            FieldPanel('label'),
            FieldPanel('athan_label'),
            FieldPanel('iqama_label'),
        ]),
        FieldRowPanel([
            FieldPanel('show'),
            FieldPanel('play_athan'),
            FieldPanel('play_iqama'),
            FieldPanel('next_prayer'),
        ]),
    ]

    class Meta:
        abstract = True


class PrayerSettingsPrayerTimesPage(PrayerSettings, Orderable):
    page = ParentalKey("home.PrayerTimesPage", on_delete=models.CASCADE, related_name='prayers')


class PrayerSettingsAdsPage(PrayerSettings, Orderable):
    page = ParentalKey("home.SlideshowPage", on_delete=models.CASCADE, related_name='prayers')
