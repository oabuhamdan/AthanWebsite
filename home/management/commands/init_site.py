# yourapp/management/commands/init_site.py
import os

from django.core.files import File
from django.core.management.base import BaseCommand
from wagtail.models import Page, Site

from AthanWebsite.settings import base
from home.models import SiteRootPage, MosqueSettings
from django.contrib.auth import get_user_model

class Command(BaseCommand):
    help = 'Ensures SiteRootPage exists'

    def handle(self, *args, **kwargs):
        site = Site.objects.first()
        self.init_root(site)
        self.init_name(site)

    def init_root(self, site):
        site_root = SiteRootPage.objects.first()
        if not site_root:
            root = Page.get_first_root_node()
            site_root = SiteRootPage(title='Site Root', slug='site-root')
            root.add_child(instance=site_root)
            site_root.save_revision().publish()
            if site:
                site.root_page = site_root
                site.save()

            self.stdout.write(self.style.SUCCESS('Site root page created'))
        else:
            self.stdout.write('Site root page already exists')

    def init_name(self, site):
        name = os.getenv("MASJID_NAME", "Masjid Name")

        settings_obj, created = MosqueSettings.objects.get_or_create(site=site)
        settings_obj.mosque_name = name

        settings_obj.save()
        self.stdout.write(self.style.SUCCESS("MosqueSettings initialized"))
