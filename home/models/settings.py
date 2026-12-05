from django.db import models
from wagtail.admin.panels import FieldPanel, FieldRowPanel, MultiFieldPanel, TabbedInterface, ObjectList, InlinePanel
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.models import Orderable
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from colorfield.fields import ColorField

class AthkarItem(Orderable):
    setting = ParentalKey('home.MosqueSettings', on_delete=models.CASCADE, related_name='athkar_items')
    arabic_text = models.TextField(help_text="Arabic text for the Athkar")
    english_text = models.TextField(help_text="English text for the Athkar")
    duration = models.PositiveSmallIntegerField(default=1, help_text="Duration to show this slide (in seconds)")

    panels = [
        FieldPanel('duration'),
        FieldPanel('arabic_text'),
        FieldPanel('english_text'),
    ]

@register_setting
class MosqueSettings(BaseSiteSetting, ClusterableModel):

    METHOD_CHOICES = [
        (0, '0 - Jafari / Shia Ithna-Ashari'),
        (1, '1 - University of Islamic Sciences, Karachi'),
        (2, '2 - Islamic Society of North America (ISNA)'),
        (3, '3 - Muslim World League'),
        (4, '4 - Umm Al-Qura University, Makkah'),
        (5, '5 - Egyptian General Authority of Survey'),
        (7, '7 - Institute of Geophysics, University of Tehran'),
        (8, '8 - Gulf Region'),
        (9, '9 - Kuwait'),
        (10, '10 - Qatar'),
        (11, '11 - Majlis Ugama Islam Singapura'),
        (12, '12 - Union des organisations islamiques de France'),
        (13, '13 - Diyanet İşleri Başkanlığı, Turkey'),
        (14, '14 - Spiritual Administration of Muslims of Russia'),
        (15, '15 - Moonsighting Committee Worldwide'),
        (16, '16 - Dubai (experimental)'),
        (99, '99 - Custom (not configured)'),
    ]

    SCHOOL_CHOICES = [
        (0, 'Shafi (standard)'),
        (1, 'Hanafi'),
    ]

    LATITUDE_ADJUSTMENT_CHOICES = [
        (0, 'None (default)'),
        (1, 'Middle of the Night'),
        (2, 'One Seventh'),
        (3, 'Angle Based'),
    ]

    mosque_name = models.CharField(max_length=255)
    logo = models.ForeignKey(
        'home.CustomImage',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )
    city = models.CharField(max_length=100, default='Arlington')
    country = models.CharField(max_length=100, default='USA')
    athan_audio = models.FileField(upload_to='audio/', null=True, blank=True)
    iqama_audio = models.FileField(upload_to='audio/', null=True, blank=True)
    main_color = ColorField(default='#000000')
    secondary_color = ColorField(default='#000000')
    sunrise_label = models.CharField(max_length=100, default='Sunrise', help_text="Label for Sunrise")
    ishraq_label = models.CharField(max_length=100, default='Ishraq', help_text="Label for Ishraq")

    # --- Post-Prayer Settings ---
    blank_screen_for_prayers = models.BooleanField(default=True, help_text="Blank screen after regular prayers")
    show_athkar_for_prayers = models.BooleanField(default=True, help_text="Show Athkar slideshow after regular prayers")
    blank_screen_time_for_prayers = models.PositiveSmallIntegerField(default=10, help_text="Duration to blank screen for regular prayers (in minutes)")

    blank_screen_for_jumaa = models.BooleanField(default=True, help_text="Blank screen during Jumu'ah")
    show_athkar_for_jumaa = models.BooleanField(default=True, help_text="Show Athkar slideshow after Jumu'ah")
    blank_screen_time_for_jumaa = models.PositiveSmallIntegerField(default=10, help_text="Duration to blank screen for Jumu'ah (in minutes)")
    athkar_font_multiplier = models.FloatField(default=1.0, help_text="Font size multiplier for Athkar")

    # --- Advanced Athan API Settings ---
    calculation_method = models.IntegerField(
        choices=METHOD_CHOICES, null=True, blank=True,
        help_text="Calculation method for prayer times. Leave blank for auto-detect by location."
    )
    school = models.IntegerField(
        choices=SCHOOL_CHOICES, default=0,
        help_text="Juristic school for Asr prayer timing."
    )
    latitude_adjustment_method = models.IntegerField(
        choices=LATITUDE_ADJUSTMENT_CHOICES, default=0,
        help_text="Adjustment method for higher latitudes."
    )
    tune_imsak = models.SmallIntegerField(default=0, verbose_name="Imsak offset (min)")
    tune_fajr = models.SmallIntegerField(default=0, verbose_name="Fajr offset (min)")
    tune_sunrise = models.SmallIntegerField(default=0, verbose_name="Sunrise offset (min)")
    tune_dhuhr = models.SmallIntegerField(default=0, verbose_name="Dhuhr offset (min)")
    tune_asr = models.SmallIntegerField(default=0, verbose_name="Asr offset (min)")
    tune_maghrib = models.SmallIntegerField(default=0, verbose_name="Maghrib offset (min)")
    tune_sunset = models.SmallIntegerField(default=0, verbose_name="Sunset offset (min)")
    tune_isha = models.SmallIntegerField(default=0, verbose_name="Isha offset (min)")
    tune_midnight = models.SmallIntegerField(default=0, verbose_name="Midnight offset (min)")

    identity_panels = [
        FieldRowPanel([
            FieldPanel('mosque_name'),
            FieldPanel('logo'),
        ], heading="Mosque Identity"),
    ]

    athan_panels = [
        FieldRowPanel([
            FieldPanel('city'),
            FieldPanel('country'),
        ], heading="Location"),
        MultiFieldPanel([
            FieldPanel('calculation_method'),
            FieldRowPanel([
                FieldPanel('school'),
                FieldPanel('latitude_adjustment_method'),
            ]),
            MultiFieldPanel([
                FieldRowPanel([
                    FieldPanel('tune_imsak'),
                    FieldPanel('tune_fajr'),
                    FieldPanel('tune_sunrise'),
                ]),
                FieldRowPanel([
                    FieldPanel('tune_dhuhr'),
                    FieldPanel('tune_asr'),
                    FieldPanel('tune_maghrib'),
                ]),
                FieldRowPanel([
                    FieldPanel('tune_sunset'),
                    FieldPanel('tune_isha'),
                    FieldPanel('tune_midnight'),
                ]),
            ], heading="Fine-Tune Prayer Times (minutes offset)"),
        ], heading="Advanced Settings", classname="collapsible collapsed"),
    ]

    display_panels = [
        FieldRowPanel([
            FieldPanel('main_color'),
            FieldPanel('secondary_color'),
        ], heading="Colors"),
        FieldRowPanel([
            FieldPanel('sunrise_label'),
            FieldPanel('ishraq_label'),
        ], heading="Labels"),
    ]

    post_prayer_panels = [
        MultiFieldPanel([
            FieldRowPanel([
                FieldPanel('blank_screen_for_prayers'),
                FieldPanel('show_athkar_for_prayers'),
                FieldPanel('blank_screen_time_for_prayers'),
            ]),
        ], heading="Regular Prayers"),
        MultiFieldPanel([
            FieldRowPanel([
                FieldPanel('blank_screen_for_jumaa'),
                FieldPanel('show_athkar_for_jumaa'),
                FieldPanel('blank_screen_time_for_jumaa'),
            ]),
        ], heading="Jumu'ah"),
        FieldPanel('athkar_font_multiplier'),
        InlinePanel('athkar_items', label="Athkar Items", heading="Athkar Slideshow Items"),
    ]

    audio_panels = [
        FieldRowPanel([
            FieldPanel('athan_audio'),
            FieldPanel('iqama_audio'),
        ], heading="Audio Files"),
    ]

    edit_handler = TabbedInterface([
        ObjectList(identity_panels, heading='Identity'),
        ObjectList(athan_panels, heading='Athan Settings'),
        ObjectList(display_panels, heading='Display'),
        ObjectList(audio_panels, heading='Audio'),
        ObjectList(post_prayer_panels, heading='Post Prayer'),
    ])

    def get_tune_string(self):
        """Returns the tune parameter string for the Aladhan API."""
        values = [
            self.tune_imsak, self.tune_fajr, self.tune_sunrise,
            self.tune_dhuhr, self.tune_asr, self.tune_maghrib,
            self.tune_sunset, self.tune_isha, self.tune_midnight,
        ]
        if any(v != 0 for v in values):
            return ','.join(str(v) for v in values)
        return ''

    def save(self, *args, **kwargs):
        if self.pk:
            old = MosqueSettings.objects.get(pk=self.pk)
            if old.athan_audio and self.athan_audio and old.athan_audio != self.athan_audio:
                old.athan_audio.delete(save=False)
            if old.iqama_audio and self.iqama_audio and old.iqama_audio != self.iqama_audio:
                old.iqama_audio.delete(save=False)
        super().save(*args, **kwargs)


from wagtail.admin.panels import FieldPanel, FieldRowPanel, MultiFieldPanel, TabbedInterface, ObjectList, InlinePanel
from wagtail.models import Orderable
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel

class FajrIqamaDateRange(Orderable):
    setting = ParentalKey('home.IqamaSettings', on_delete=models.CASCADE, related_name='fajr_date_ranges')
    start_date = models.DateField()
    end_date = models.DateField()
    time = models.TimeField()

class DhuhrIqamaDateRange(Orderable):
    setting = ParentalKey('home.IqamaSettings', on_delete=models.CASCADE, related_name='dhuhr_date_ranges')
    start_date = models.DateField()
    end_date = models.DateField()
    time = models.TimeField()

class AsrIqamaDateRange(Orderable):
    setting = ParentalKey('home.IqamaSettings', on_delete=models.CASCADE, related_name='asr_date_ranges')
    start_date = models.DateField()
    end_date = models.DateField()
    time = models.TimeField()

class MaghribIqamaDateRange(Orderable):
    setting = ParentalKey('home.IqamaSettings', on_delete=models.CASCADE, related_name='maghrib_date_ranges')
    start_date = models.DateField()
    end_date = models.DateField()
    time = models.TimeField()

class IshaIqamaDateRange(Orderable):
    setting = ParentalKey('home.IqamaSettings', on_delete=models.CASCADE, related_name='isha_date_ranges')
    start_date = models.DateField()
    end_date = models.DateField()
    time = models.TimeField()

@register_setting
class IqamaSettings(ClusterableModel, BaseSiteSetting):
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

    csv_upload = models.FileField(upload_to='csvs/', null=True, blank=True, help_text="Upload CSV to populate ranges.")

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

    edit_handler = TabbedInterface([
        ObjectList(panels, heading='Default Times'),
        ObjectList([
            FieldPanel('csv_upload'),
            InlinePanel('fajr_date_ranges', label="Fajr Date Ranges"),
            InlinePanel('dhuhr_date_ranges', label="Dhuhr Date Ranges"),
            InlinePanel('asr_date_ranges', label="Asr Date Ranges"),
            InlinePanel('maghrib_date_ranges', label="Maghrib Date Ranges"),
            InlinePanel('isha_date_ranges', label="Isha Date Ranges"),
        ], heading='Date Ranges'),
    ])

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.csv_upload:
            import csv
            from datetime import datetime
            try:
                self.csv_upload.open('r')
                content = self.csv_upload.read().decode('utf-8').splitlines()
                reader = csv.DictReader(content)
                
                self.fajr_date_ranges.all().delete()
                self.dhuhr_date_ranges.all().delete()
                self.asr_date_ranges.all().delete()
                self.maghrib_date_ranges.all().delete()
                self.isha_date_ranges.all().delete()

                for row in reader:
                    prayer_code = int(row['prayer'].strip())
                    start_date = datetime.strptime(row['from'].strip(), '%d-%m-%Y').date()
                    end_date = datetime.strptime(row['to'].strip(), '%d-%m-%Y').date()
                    time_val = datetime.strptime(row['time'].strip(), '%H:%M').time()

                    if prayer_code == 1:
                        self.fajr_date_ranges.create(start_date=start_date, end_date=end_date, time=time_val)
                    elif prayer_code == 2:
                        self.dhuhr_date_ranges.create(start_date=start_date, end_date=end_date, time=time_val)
                    elif prayer_code == 3:
                        self.asr_date_ranges.create(start_date=start_date, end_date=end_date, time=time_val)
                    elif prayer_code == 4:
                        self.maghrib_date_ranges.create(start_date=start_date, end_date=end_date, time=time_val)
                    elif prayer_code == 5:
                        self.isha_date_ranges.create(start_date=start_date, end_date=end_date, time=time_val)
            except Exception as e:
                print("Error parsing CSV:", e)
            finally:
                self.csv_upload.delete(save=False)
