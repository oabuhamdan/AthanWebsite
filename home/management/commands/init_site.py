import datetime
import os

from django.core.management.base import BaseCommand
from wagtail.models import Page, Site

from home.models.jumaa import JumaaItems
from home.models import DisplaySettings, HomeSettings, IqamaSettings, JumaaSettings, MosqueSettings


def default_home_body(mosque_name):
    """Welcome content for a brand-new home page (StreamField raw data)."""
    return [
        {"type": "banner", "value": {
            "heading": f"Welcome to {mosque_name}",
            "subheading": "Prayer times, announcements and community updates.",
            "image": None, "button_text": "", "button_url": "",
        }},
        {"type": "announcement", "value": {
            "title": "Today's prayer times",
            "body": '<p>See the live prayer screen with the countdown to the next prayer: '
                    '<a href="/prayer-times/">open the prayer times screen</a>.</p>',
            "date": None, "urgency": "normal",
        }},
        {"type": "prayer_widget", "value": {"heading": "Prayer Times"}},
    ]


class Command(BaseCommand):
    help = ("Ensures a default site and its settings exist and seeds defaults for anything "
            "empty. Never overwrites values that already exist (safe to run on every start).")

    def handle(self, *args, **kwargs):
        site = self.ensure_site()
        self.ensure_settings(site)

    def ensure_site(self):
        site = Site.objects.filter(is_default_site=True).first() or Site.objects.first()
        if site:
            return site
        # Wagtail requires every Site to have a root page; any plain page will do since the
        # site is driven by settings. Prefer the first real page, else the tree root.
        root = Page.objects.filter(depth=2).order_by("path").first() or Page.get_first_root_node()
        site = Site.objects.create(
            hostname="localhost", port=80, is_default_site=True,
            root_page=root, site_name="Default",
        )
        self.stdout.write(self.style.SUCCESS("Created default Wagtail Site"))
        return site

    def ensure_settings(self, site):
        # MASJID_NAME only seeds the name when settings are first created, so
        # restarting the container can never reset a name edited in the admin.
        mosque, created = MosqueSettings.objects.get_or_create(
            site=site, defaults={"mosque_name": os.getenv("MASJID_NAME", "Masjid Name")},
        )
        if created:
            self.stdout.write(self.style.SUCCESS("MosqueSettings created"))
        for model in (DisplaySettings, IqamaSettings):
            model.for_site(site)

        # Home page: seed content only while the body is empty. An admin who
        # deliberately empties it gets the welcome content back on restart; to
        # keep the page empty they should keep at least one block (e.g. spacer).
        home = HomeSettings.for_site(site)
        if len(home.body) == 0:
            home.body = default_home_body(mosque.mosque_name)
            home.save()
            self.stdout.write(self.style.SUCCESS("Seeded default home page content"))

        # Jumu'ah: only when the site has no times at all.
        jumaa = JumaaSettings.for_site(site)
        if not jumaa.jumaa_times.all():
            jumaa.jumaa_times.add(JumaaItems(label="Jumu'ah", time=datetime.time(13, 0)))
            jumaa.save()
            self.stdout.write(self.style.SUCCESS("Seeded default Jumu'ah time"))
