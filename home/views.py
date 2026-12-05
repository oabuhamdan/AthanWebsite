from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from wagtail.models import Site

from home.iqama import iqama_value
from home.iqama_csv import TEMPLATE_CSV
from home.models import DisplaySettings, HomeSettings, IqamaSettings, JumaaSettings, MosqueSettings


def _site(request):
    site = Site.find_for_request(request) or Site.objects.filter(is_default_site=True).first()
    if site is None:
        raise Http404("No site configured")
    return site


def _file_url(f):
    return f.url if f else ""


@never_cache
def home(request):
    site = _site(request)
    return render(request, "home_page.html", {"page": HomeSettings.for_site(site)})


@never_cache
def prayer_times(request):
    site = _site(request)
    display = DisplaySettings.for_site(site)
    style = display.template_choice if 1 <= display.template_choice <= 6 else 1
    return render(request, f"style{style}.html", {"page": display})


@never_cache
def config_api(request):
    """Single JSON document with everything the prayer-times screen needs."""
    site = _site(request)
    mosque = MosqueSettings.for_site(site)
    display = DisplaySettings.for_site(site)
    iqama = IqamaSettings.for_site(site)
    jumaa = JumaaSettings.for_site(site)

    slideshow = []
    for block in display.slideshow:
        img = block.value
        if img and not getattr(img, "is_expired", False):
            slideshow.append(img.file.url)

    data = {
        "mosque": {
            "name": mosque.mosque_name,
            "logo": _file_url(mosque.logo.file) if mosque.logo else "",
            "main_color": mosque.main_color,
            "secondary_color": mosque.secondary_color,
            "sunrise_label": mosque.sunrise_label,
            "ishraq_label": mosque.ishraq_label,
            "athan_audio": _file_url(mosque.athan_audio),
            "iqama_audio": _file_url(mosque.iqama_audio),
        },
        "general": {
            "country": mosque.country,
            "city": mosque.city,
            "method": mosque.calculation_method,
            "school": mosque.school,
            "latitude_adjustment_method": mosque.latitude_adjustment_method,
            "tune": mosque.get_tune_string(),
            "theme": display.template_choice,
            "show_ampm": display.show_ampm,
            "show_ampm_label": display.show_ampm_label,
            "athan_popup": display.show_athan_popup,
            "iqama_popup": display.show_iqama_popup,
            "show_jumaa_times": display.show_jumaa_times,
        },
        "post_prayer": {
            "blank_for_prayers": mosque.blank_screen_for_prayers,
            "athkar_for_prayers": mosque.show_athkar_for_prayers,
            "blank_time_prayers": mosque.blank_screen_time_for_prayers,
            "blank_for_jumaa": mosque.blank_screen_for_jumaa,
            "athkar_for_jumaa": mosque.show_athkar_for_jumaa,
            "blank_time_jumaa": mosque.blank_screen_time_for_jumaa,
            "athkar_items": [
                {"arabic": a.arabic_text, "english": a.english_text, "duration": a.duration}
                for a in mosque.athkar_items.all()
            ],
        },
        "jumaa_times": [
            {"label": j.label, "time": j.time.strftime("%H:%M")} for j in jumaa.jumaa_times.all()
        ],
        "ads": {
            "slideshow": slideshow,
            "slideshow_speed": display.slideshow_speed,
            "ticker": [b.value for b in display.ticker],
            "ticker_speed": display.ticker_speed,
        },
        "fonts": {
            "labels": display.font_multiplier_labels,
            "headers": display.font_multiplier_headers,
            "time_values": display.font_multiplier_time_values,
            "footers": display.font_multiplier_footers,
            "ticker": display.font_multiplier_ticker,
            "athkar": mosque.athkar_font_multiplier,
        },
        "prayers": [
            {
                "name": p.name, "label": p.label,
                "athan_label": p.athan_label, "iqama_label": p.iqama_label,
                "show": p.show, "play_athan": p.play_athan, "play_iqama": p.play_iqama,
                "next_prayer": p.next_prayer,
                "iqama": iqama_value(iqama, p.name),
            }
            for p in display.prayers.all()
        ],
    }
    return JsonResponse(data)


def iqama_csv_template(request):
    """Example CSV the admin can fill in and upload under Prayer Times & Iqama."""
    response = HttpResponse(TEMPLATE_CSV, content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="iqama-date-ranges.csv"'
    return response
