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


def _hex_to_rgb(value):
    value = (value or "").strip().lstrip("#")
    if len(value) == 3:
        value = "".join(c * 2 for c in value)
    try:
        return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


@register.filter(name="contrast_color")
def contrast_color(color):
    """Return near-black or white, whichever is more readable on the given hex colour."""
    rgb = _hex_to_rgb(color)
    if rgb is None:
        return "#ffffff"

    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (lin(c) for c in rgb)
    luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return "#111827" if luminance > 0.179 else "#ffffff"
