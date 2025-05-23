from django.core.validators import MaxValueValidator
from django.db import models
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from wagtail import blocks, images
from wagtail.admin.panels import FieldPanel, FieldRowPanel, InlinePanel, MultiFieldPanel
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.fields import StreamField
from wagtail.images.blocks import ImageChooserBlock
from wagtail.models import Page
from wagtail.models import Page

from home.panels import PrayersInlinePanel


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
    ishraq_after = models.PositiveSmallIntegerField(null=True, blank=True, default=15)

    panels = [
        MultiFieldPanel([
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
            FieldPanel('ishraq_after', heading="Ishraq"),
        ])
    ]


class JumaaItems(models.Model):
    settings = ParentalKey('home.JumaaSettings', on_delete=models.CASCADE, related_name='jumaa_times')
    label = models.CharField(max_length=255)
    time = models.TimeField()

    panels = [
        FieldRowPanel([
            FieldPanel('label'),
            FieldPanel('time'),
        ])
    ]


@register_setting
class JumaaSettings(BaseSiteSetting, ClusterableModel):
    panels = [
        InlinePanel('jumaa_times', label="Jumaa Times", min_num=0, max_num=5),
    ]


class PrayerItem(models.Model):
    page = ParentalKey("home.PrayerTimesPage", on_delete=models.CASCADE, related_name='prayers')
    name = models.CharField(default="", editable=False)
    label = models.CharField(default="")
    athan_label = models.CharField(default="")
    iqama_label = models.CharField(default="")
    show = models.BooleanField(default=True)
    play_athan = models.BooleanField(default=True)
    play_iqama = models.BooleanField(default=True)
    next_prayer = models.BooleanField(default=True)

    panels = [
        FieldRowPanel([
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


class PrayerTimesPage(Page):
    template_choice = models.PositiveSmallIntegerField(default=1, validators=[MaxValueValidator(10)])
    time_before_iqama = models.PositiveSmallIntegerField(default=30)
    show_iqama_popup = models.BooleanField(default=True)

    content_panels = Page.content_panels + [
        FieldRowPanel([
            FieldPanel('template_choice'),
            FieldPanel('time_before_iqama'),
            FieldPanel('show_iqama_popup'),
        ], heading="General Settings"),
        PrayersInlinePanel(
            'prayers',
            min_num=1,  # Minimum number of items
            allow_delete=True
        ),
    ]

    def get_template(self, request, *args, **kwargs):
        return f'prayer_times{self.template_choice}.html'

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request)
        return context


class SlideshowPage(Page):
    slideshow = StreamField([
        ('image', images.blocks.ImageChooserBlock()),
    ], blank=True, use_json_field=True)
    ticker = StreamField([
        ('text', blocks.RichTextBlock()),
    ], blank=True, use_json_field=True)
    slideshow_speed = models.IntegerField(default=5, help_text="Seconds per slide")
    ticker_speed = models.IntegerField(default=50, help_text="Pixels per second")
    compact_times_position = models.CharField(
        max_length=10,
        choices=[('left', 'Left'), ('right', 'Right'), ('top', 'Top'), ('bottom', 'Bottom'),
                 ("left_right", "Left/Right"), ("top_bottom", "Top/Bottom")],
        default='right'
    )

    content_panels = Page.content_panels + [
        FieldPanel('slideshow'),
        FieldPanel('ticker'),
        FieldPanel('slideshow_speed'),
        FieldPanel('ticker_speed'),
        FieldPanel('compact_times_position'),
    ]
