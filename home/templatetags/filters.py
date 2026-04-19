from django import template
from wagtail.models import Site

from home.models import IqamaSettings

register = template.Library()


@register.filter(name="iqama_time")
def iqama_time(prayer_name):
    from django.utils import timezone
    site = Site.objects.get(is_default_site=True)
    settings = IqamaSettings.for_site(site)

    if prayer_name in ['Fajr', 'Dhuhr', 'Asr', 'Maghrib', 'Isha']:
        today = timezone.now().date()
        manager_name = f"{prayer_name.lower()}_date_ranges"
        manager = getattr(settings, manager_name, None)
        if manager:
            active_range = manager.filter(
                start_date__lte=today,
                end_date__gte=today
            ).first()
            if active_range:
                return active_range.time.strftime("%H:%M")

    iqama_time = getattr(settings, f"{prayer_name.lower()}_iqama_time", None)
    iqama_time = iqama_time.strftime("%H:%M") if iqama_time else None
    iqama_after = getattr(settings, f"{prayer_name.lower()}_iqama_after", None)
    return iqama_time if iqama_time else iqama_after
