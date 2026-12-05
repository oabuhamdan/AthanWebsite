from django import template
from wagtail.models import Site

from home.iqama import iqama_value
from home.models import IqamaSettings

register = template.Library()


@register.filter(name="iqama_time")
def iqama_time(prayer_name):
    site = Site.objects.filter(is_default_site=True).first() or Site.objects.first()
    if site is None:
        return ""
    value = iqama_value(IqamaSettings.for_site(site), prayer_name)
    return "" if value is None else value
