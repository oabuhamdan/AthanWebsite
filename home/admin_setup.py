"""Setup checklist shown on the admin landing page ("Mosque Setup")."""
from django.urls import reverse
from wagtail.admin.ui.components import Component
from wagtail.models import Site

from home.models import HomeSettings, IqamaSettings, MosqueSettings

DEFAULT_MOSQUE_NAMES = ('', 'Masjid Name')
# Untouched defaults count as "to do". Tradeoff: a mosque that really is in
# Arlington, USA (or really likes the default green pair) shows these items as
# "To do" until the admin re-saves a different value / any other pair.
DEFAULT_LOCATION = ('arlington', 'usa')
DEFAULT_COLOR_PAIRS = (('#000000', '#000000'), ('#1b4332', '#52b788'))
IQAMA_RANGE_RELATIONS = (
    'fajr_date_ranges', 'dhuhr_date_ranges', 'asr_date_ranges',
    'maghrib_date_ranges', 'isha_date_ranges',
)


def settings_url(model):
    return reverse('wagtailsettings:edit', args=[model._meta.app_label, model._meta.model_name])


def get_site(request):
    return Site.find_for_request(request) or Site.objects.filter(is_default_site=True).first()


def setup_checklist(site):
    """Return the checklist items (dict: title, hint, done, url) for the given site."""
    mosque = MosqueSettings.for_site(site)
    iqama = IqamaSettings.for_site(site)
    home = HomeSettings.for_site(site)

    iqama_fixed = any(
        getattr(iqama, f'{p}_iqama_time') for p in ('fajr', 'dhuhr', 'asr', 'maghrib', 'isha')
    )
    iqama_ranges = any(getattr(iqama, rel).exists() for rel in IQAMA_RANGE_RELATIONS)

    return [
        {
            'title': 'Mosque name and logo',
            'hint': 'Shown on the prayer screen and the home page.',
            'done': mosque.mosque_name.strip() not in DEFAULT_MOSQUE_NAMES and bool(mosque.logo_id),
            'url': settings_url(MosqueSettings),
        },
        {
            'title': 'City and country',
            'hint': 'Set your city so prayer times are correct.',
            'done': bool(mosque.city.strip() and mosque.country.strip())
            and (mosque.city.strip().lower(), mosque.country.strip().lower()) != DEFAULT_LOCATION,
            'url': settings_url(MosqueSettings),
        },
        {
            'title': 'Iqama times',
            'hint': 'Set a fixed time or a date range. Otherwise iqama is "minutes after athan".',
            'done': iqama_fixed or iqama_ranges,
            'url': settings_url(IqamaSettings),
        },
        {
            'title': 'Mosque colours',
            'hint': 'Pick the main and secondary colours of the prayer screen.',
            'done': (mosque.main_color.lower(), mosque.secondary_color.lower()) not in DEFAULT_COLOR_PAIRS,
            'url': settings_url(MosqueSettings),
        },
        {
            'title': 'Home page content',
            'hint': 'Add announcements, banners or the prayer times widget.',
            'done': len(home.body) > 0,
            'url': settings_url(HomeSettings),
        },
    ]


class MosqueSetupPanel(Component):
    name = 'mosque_setup'
    order = 10
    template_name = 'wagtailadmin/home/mosque_setup.html'

    def __init__(self, request):
        self.request = request

    def get_context_data(self, parent_context):
        site = get_site(self.request)
        items = setup_checklist(site) if site else []
        done = sum(1 for item in items if item['done'])
        return {
            'items': items,
            'done_count': done,
            'total_count': len(items),
            'all_done': bool(items) and done == len(items),
            'home_url': '/',
            'screen_url': '/prayer-times/',
        }
