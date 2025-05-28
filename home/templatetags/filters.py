from django import template
from wagtail.models import Site

from home.models import IqamaSettings

register = template.Library()


@register.filter(name="iqama_time")
def iqama_time(prayer_name):
    site = Site.objects.get(is_default_site=True)
    settings = IqamaSettings.for_site(site)
    iqama_time = getattr(settings, f"{prayer_name.lower()}_iqama_time", None)
    iqama_time = iqama_time.strftime("%H:%M") if iqama_time else None
    iqama_after = getattr(settings, f"{prayer_name.lower()}_iqama_after", None)
    return iqama_time if iqama_time else iqama_after
