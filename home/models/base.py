from django.core.exceptions import ValidationError
from django.db import models
from wagtail.models import Page


class SiteRootPage(Page):
    template = 'site_root_page.html'
    subpage_types = ['home.PrayerTimesPage', 'home.GeneralPage']
    parent_page_types = []

    def delete(self, *args, **kwargs):
        raise ValidationError("SiteRootPage cannot be deleted. Please delete its subpages instead.")

class PrayerPageMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.id:
            self._create_default_prayers()

    def _create_default_prayers(self):
        default_prayers = ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"]
        prayers = []
        for prayer in default_prayers:
            prayer = self.prayers.model(name=prayer, label=prayer, page=self)
            prayers.append(prayer)
        self.prayers.add(*prayers)

class AbstractPrayerTimesPage(PrayerPageMixin, Page):
    show_athan_popup = models.BooleanField(default=True)
    show_iqama_popup = models.BooleanField(default=True)
    show_jumaa_times = models.BooleanField(default=True)
    show_ampm = models.BooleanField(default=False, verbose_name="12/24 hr format")
    show_ampm_label = models.BooleanField(default=True, verbose_name="Show AM/PM label")

    class Meta:
        abstract = True
