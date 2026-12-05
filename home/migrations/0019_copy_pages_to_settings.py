from django.db import migrations

COPIED_FIELDS = [
    "template_choice", "show_athan_popup", "show_iqama_popup", "show_jumaa_times", "show_ampm", "show_ampm_label",
    "slideshow_speed", "ticker_speed", "font_multiplier_labels", "font_multiplier_headers",
    "font_multiplier_time_values", "font_multiplier_footers", "font_multiplier_ticker",
]


def copy_pages(apps, schema_editor):
    Site = apps.get_model("wagtailcore", "Site")
    PrayerTimesPage = apps.get_model("home", "PrayerTimesPage")
    PrayerSettingsPage = apps.get_model("home", "PrayerSettingsPrayerTimesPage")
    GeneralPage = apps.get_model("home", "GeneralPage")
    DisplaySettings = apps.get_model("home", "DisplaySettings")
    PrayerDisplay = apps.get_model("home", "PrayerDisplay")
    HomeSettings = apps.get_model("home", "HomeSettings")

    site = Site.objects.filter(is_default_site=True).first() or Site.objects.first()
    if site is None:
        return

    page = PrayerTimesPage.objects.order_by("pk").first()
    if page is not None:
        display, _ = DisplaySettings.objects.get_or_create(site=site)
        for field in COPIED_FIELDS:
            setattr(display, field, getattr(page, field))
        display.template_choice = min(max(display.template_choice, 1), 6)
        display.slideshow = list(page.slideshow.raw_data)
        display.ticker = list(page.ticker.raw_data)
        display.save()
        old_prayers = list(PrayerSettingsPage.objects.filter(page=page).order_by("sort_order"))
        if not old_prayers:
            for i, name in enumerate(["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"]):
                PrayerDisplay.objects.create(setting=display, sort_order=i, name=name, label=name,
                                             athan_label="Athan", iqama_label="Iqama")
        if not display.prayers.exists():
            for p in old_prayers:
                PrayerDisplay.objects.create(
                    setting=display, sort_order=p.sort_order, name=p.name, label=p.label,
                    athan_label=p.athan_label, iqama_label=p.iqama_label, show=p.show,
                    play_athan=p.play_athan, play_iqama=p.play_iqama, next_prayer=p.next_prayer,
                )

    general = GeneralPage.objects.order_by("pk").first()
    if general is not None:
        home, _ = HomeSettings.objects.get_or_create(site=site)
        home.body = list(general.body.raw_data)
        home.save()


class Migration(migrations.Migration):
    dependencies = [("home", "0018_display_ampm_label_ticker_font")]
    operations = [migrations.RunPython(copy_pages, migrations.RunPython.noop)]
