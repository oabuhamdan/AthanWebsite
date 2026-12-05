import os

from django.core.management.base import BaseCommand
from wagtail.models import Page, Site

from home.models import DisplaySettings, HomeSettings, IqamaSettings, JumaaSettings, MosqueSettings


class Command(BaseCommand):
    help = "Ensures a default site and its settings exist. Never overwrites existing settings."

    def handle(self, *args, **kwargs):
        site = self.ensure_site()
        self.ensure_settings(site)

    def ensure_site(self):
        site = Site.objects.filter(is_default_site=True).first() or Site.objects.first()
        if site:
            return site
        root = Page.get_first_root_node()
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
        for model in (DisplaySettings, HomeSettings, IqamaSettings, JumaaSettings):
            model.for_site(site)
