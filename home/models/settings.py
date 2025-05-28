from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.admin.panels import FieldPanel, FieldRowPanel
from django.db import models


@register_setting
class MosqueSettings(BaseSiteSetting):
    mosque_name = models.CharField(max_length=255)
    logo = models.ForeignKey(
        'wagtailimages.Image',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )
    city = models.CharField(max_length=100, default='Arlington')
    country = models.CharField(max_length=100, default='USA')
    athan_audio = models.FileField(upload_to='audio/', null=True, blank=True)
    iqama_audio = models.FileField(upload_to='audio/', null=True, blank=True)
    main_color = models.CharField(max_length=7, default='#000000')
    secondary_color = models.CharField(max_length=7, default='#000000')

    panels = [
        FieldRowPanel([
            FieldPanel('mosque_name'),
            FieldPanel('logo'),
        ], heading="Mosque Info"),
        FieldRowPanel([
            FieldPanel('city'),
            FieldPanel('country'),
        ], heading="Location"),
        FieldRowPanel([
            FieldPanel('athan_audio'),
            FieldPanel('iqama_audio'),
        ], heading="Audio Files"),
        FieldRowPanel([
            FieldPanel('main_color'),
            FieldPanel('secondary_color'),
        ], heading="Colors"),
    ]

    def save(self, *args, **kwargs):
        if self.pk:
            old = MosqueSettings.objects.get(pk=self.pk)
            if old.athan_audio and self.athan_audio and old.athan_audio != self.athan_audio:
                old.athan_audio.delete(save=False)
            if old.iqama_audio and self.iqama_audio and old.iqama_audio != self.iqama_audio:
                old.iqama_audio.delete(save=False)
        super().save(*args, **kwargs)


@register_setting
class IqamaSettings(BaseSiteSetting):
    fajr_iqama_time = models.TimeField(null=True, blank=True)
    fajr_iqama_after = models.PositiveSmallIntegerField(null=True, blank=True, default=30)
    dhuhr_iqama_time = models.TimeField(null=True, blank=True)
    dhuhr_iqama_after = models.PositiveSmallIntegerField(null=True, blank=True, default=30)
    asr_iqama_time = models.TimeField(null=True, blank=True)
    asr_iqama_after = models.PositiveSmallIntegerField(null=True, blank=True, default=30)
    maghrib_iqama_time = models.TimeField(null=True, blank=True)
    maghrib_iqama_after = models.PositiveSmallIntegerField(null=True, blank=True, default=10)
    isha_iqama_time = models.TimeField(null=True, blank=True)
    isha_iqama_after = models.PositiveSmallIntegerField(null=True, blank=True, default=15)
    sunrise_iqama_after = models.PositiveSmallIntegerField(null=True, blank=True, default=15,
                                                           verbose_name="Ishraq After")

    panels = [
        FieldRowPanel([
            FieldPanel('fajr_iqama_after'),
            FieldPanel('fajr_iqama_time'),
        ]),
        FieldRowPanel([
            FieldPanel('dhuhr_iqama_after'),
            FieldPanel('dhuhr_iqama_time'),
        ]),
        FieldRowPanel([
            FieldPanel('asr_iqama_after'),
            FieldPanel('asr_iqama_time'),
        ]),
        FieldRowPanel([
            FieldPanel('maghrib_iqama_after'),
            FieldPanel('maghrib_iqama_time'),
        ]),
        FieldRowPanel([
            FieldPanel('isha_iqama_after'),
            FieldPanel('isha_iqama_time'),
        ]),
        FieldPanel('sunrise_iqama_after', heading="Ishraq"),
    ]
