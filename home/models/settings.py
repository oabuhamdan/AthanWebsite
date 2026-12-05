from django.db import models
from wagtail.admin.panels import FieldPanel, FieldRowPanel, MultiFieldPanel, TabbedInterface, ObjectList, InlinePanel
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.models import Orderable
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from colorfield.fields import ColorField

class AthkarItem(Orderable):
    setting = ParentalKey('home.MosqueSettings', on_delete=models.CASCADE, related_name='athkar_items')
    arabic_text = models.TextField(verbose_name="Arabic text", help_text="The Arabic text of the dhikr.")
    english_text = models.TextField(verbose_name="English text", help_text="The English translation shown under the Arabic.")
    duration = models.PositiveSmallIntegerField(default=1, verbose_name="Show for (seconds)", help_text="How many seconds this slide stays on the screen.")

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

    mosque_name = models.CharField(max_length=255, help_text="Shown at the top of the prayer screen and on the home page.")
    logo = models.ForeignKey(
        'home.CustomImage',
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='+',
        help_text="Upload your mosque logo under Images first, then choose it here."
    )
    city = models.CharField(max_length=100, default='Arlington', help_text="Used to calculate the daily prayer times.")
    country = models.CharField(max_length=100, default='USA', help_text="Used to calculate the daily prayer times.")
    athan_audio = models.FileField(upload_to='audio/', null=True, blank=True, verbose_name="Athan sound", help_text="Audio file played at each athan. Leave empty for silence.")
    iqama_audio = models.FileField(upload_to='audio/', null=True, blank=True, verbose_name="Iqama sound", help_text="Audio file played at each iqama. Leave empty for silence.")
    main_color = ColorField(default='#1b4332', verbose_name="Main colour", help_text="Main colour of the prayer screen.")
    secondary_color = ColorField(default='#52b788', verbose_name="Secondary colour", help_text="Accent colour of the prayer screen.")
    sunrise_label = models.CharField(max_length=100, default='Sunrise', verbose_name="Sunrise name", help_text="How Sunrise is named on the screen.")
    ishraq_label = models.CharField(max_length=100, default='Ishraq', verbose_name="Ishraq name", help_text="How Ishraq is named on the screen.")

    # --- Post-Prayer Settings ---
    blank_screen_for_prayers = models.BooleanField(default=True, verbose_name="Blank the screen", help_text="Turn the screen black after the iqama of each prayer, so people can pray.")
    show_athkar_for_prayers = models.BooleanField(default=True, verbose_name="Show athkar afterwards", help_text="Show the athkar slideshow after the screen is blank.")
    blank_screen_time_for_prayers = models.PositiveSmallIntegerField(default=10, verbose_name="Blank for (seconds)", help_text="How many seconds the screen stays blank after the iqama.")

    blank_screen_for_jumaa = models.BooleanField(default=True, verbose_name="Blank the screen", help_text="Turn the screen black after the Jumu'ah iqama.")
    show_athkar_for_jumaa = models.BooleanField(default=True, verbose_name="Show athkar afterwards", help_text="Show the athkar slideshow after Jumu'ah.")
    blank_screen_time_for_jumaa = models.PositiveSmallIntegerField(default=10, verbose_name="Blank for (seconds)", help_text="How many seconds the screen stays blank after Jumu'ah.")
    athkar_font_multiplier = models.FloatField(default=1.0, verbose_name="Athkar text size", help_text="1 = normal size, 2 = twice as big.")

    # --- Advanced Athan API Settings ---
    calculation_method = models.IntegerField(
        choices=METHOD_CHOICES, null=True, blank=True,
        verbose_name="Calculation method", help_text="How prayer times are calculated. Leave empty to choose automatically from your location."
    )
    school = models.IntegerField(
        choices=SCHOOL_CHOICES, default=0,
        verbose_name="Asr calculation", help_text="Which school is used to calculate Asr."
    )
    latitude_adjustment_method = models.IntegerField(
        choices=LATITUDE_ADJUSTMENT_CHOICES, default=0,
        verbose_name="High-latitude adjustment", help_text="Only needed for far-north or far-south locations."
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
        ], heading="Mosque name and logo"),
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
            ], heading="Fine-tune prayer times (add or subtract minutes, e.g. 2 or -3)"),
        ], heading="Advanced Settings", classname="collapsible collapsed"),
    ]

    display_panels = [
        FieldRowPanel([
            FieldPanel('main_color'),
            FieldPanel('secondary_color'),
        ], heading="Colours"),
        FieldRowPanel([
            FieldPanel('sunrise_label'),
            FieldPanel('ishraq_label'),
        ], heading="Names shown on the screen"),
    ]

    post_prayer_panels = [
        MultiFieldPanel([
            FieldRowPanel([
                FieldPanel('blank_screen_for_prayers'),
                FieldPanel('show_athkar_for_prayers'),
                FieldPanel('blank_screen_time_for_prayers'),
            ]),
        ], heading="After regular prayers"),
        MultiFieldPanel([
            FieldRowPanel([
                FieldPanel('blank_screen_for_jumaa'),
                FieldPanel('show_athkar_for_jumaa'),
                FieldPanel('blank_screen_time_for_jumaa'),
            ]),
        ], heading="After Jumu'ah"),
        FieldPanel('athkar_font_multiplier'),
        InlinePanel('athkar_items', label="Athkar slide", heading="Athkar slides (shown one after another)"),
    ]

    audio_panels = [
        FieldRowPanel([
            FieldPanel('athan_audio'),
            FieldPanel('iqama_audio'),
        ], heading="Sounds"),
    ]

    edit_handler = TabbedInterface([
        ObjectList(identity_panels, heading='Name & Logo'),
        ObjectList(athan_panels, heading='Location & Calculation'),
        ObjectList(display_panels, heading='Colours & Names'),
        ObjectList(audio_panels, heading='Audio'),
        ObjectList(post_prayer_panels, heading='After Prayer'),
    ])

    class Meta:
        verbose_name = "Mosque & Location"
        verbose_name_plural = "Mosque & Location"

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
    fajr_iqama_time = models.TimeField(null=True, blank=True, verbose_name="Fajr iqama at (fixed time)", help_text="Optional. If set, this exact time is used instead of \'minutes after athan\'.")
    fajr_iqama_after = models.PositiveSmallIntegerField(null=True, blank=True, default=30, verbose_name="Fajr iqama (minutes after athan)", help_text="Used when no fixed time or date range applies.")
    dhuhr_iqama_time = models.TimeField(null=True, blank=True, verbose_name="Dhuhr iqama at (fixed time)", help_text="Optional. If set, this exact time is used instead of \'minutes after athan\'.")
    dhuhr_iqama_after = models.PositiveSmallIntegerField(null=True, blank=True, default=30, verbose_name="Dhuhr iqama (minutes after athan)", help_text="Used when no fixed time or date range applies.")
    asr_iqama_time = models.TimeField(null=True, blank=True, verbose_name="Asr iqama at (fixed time)", help_text="Optional. If set, this exact time is used instead of \'minutes after athan\'.")
    asr_iqama_after = models.PositiveSmallIntegerField(null=True, blank=True, default=30, verbose_name="Asr iqama (minutes after athan)", help_text="Used when no fixed time or date range applies.")
    maghrib_iqama_time = models.TimeField(null=True, blank=True, verbose_name="Maghrib iqama at (fixed time)", help_text="Optional. If set, this exact time is used instead of \'minutes after athan\'.")
    maghrib_iqama_after = models.PositiveSmallIntegerField(null=True, blank=True, default=10, verbose_name="Maghrib iqama (minutes after athan)", help_text="Used when no fixed time or date range applies.")
    isha_iqama_time = models.TimeField(null=True, blank=True, verbose_name="Isha iqama at (fixed time)", help_text="Optional. If set, this exact time is used instead of \'minutes after athan\'.")
    isha_iqama_after = models.PositiveSmallIntegerField(null=True, blank=True, default=15, verbose_name="Isha iqama (minutes after athan)", help_text="Used when no fixed time or date range applies.")
    sunrise_iqama_after = models.PositiveSmallIntegerField(null=True, blank=True, default=15,
                                                           verbose_name="Ishraq (minutes after sunrise)")

    csv_upload = models.FileField(upload_to='csvs/', null=True, blank=True, verbose_name="Import from CSV file", help_text="Optional. Upload a CSV with columns prayer (1=Fajr ... 5=Isha), from, to (DD-MM-YYYY) and time (HH:MM). This replaces all date ranges below.")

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
        ObjectList(panels, heading='Everyday Times'),
        ObjectList([
            FieldPanel('csv_upload'),
            InlinePanel('fajr_date_ranges', label="Fajr date range", heading="Fajr date ranges"),
            InlinePanel('dhuhr_date_ranges', label="Dhuhr date range", heading="Dhuhr date ranges"),
            InlinePanel('asr_date_ranges', label="Asr date range", heading="Asr date ranges"),
            InlinePanel('maghrib_date_ranges', label="Maghrib date range", heading="Maghrib date ranges"),
            InlinePanel('isha_date_ranges', label="Isha date range", heading="Isha date ranges"),
        ], heading='Seasonal Times (Date Ranges)'),
    ])

    class Meta:
        verbose_name = "Prayer Times & Iqama"
        verbose_name_plural = "Prayer Times & Iqama"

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
