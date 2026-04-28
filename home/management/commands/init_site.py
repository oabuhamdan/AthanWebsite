# yourapp/management/commands/init_site.py
import os

from django.core.management.base import BaseCommand
from wagtail.models import Page, Site

from home.models import MosqueSettings, GeneralPage


class Command(BaseCommand):
    help = 'Ensures an initial GeneralPage exists and configures the default Site'

    def handle(self, *args, **kwargs):
        site = Site.objects.filter(is_default_site=True).first()
        if not site:
            site = Site.objects.first()
        site = self.init_root(site)
        self.init_name(site)

    def init_root(self, site):
        welcome_page = Page.objects.filter(slug='home', title__icontains="Welcome").first()

        index_page = GeneralPage.objects.filter(slug='index').first()
        if not index_page:
            root = Page.get_first_root_node()
            index_page = GeneralPage(title='index', slug='index')
            root.add_child(instance=index_page)
            index_page.save_revision().publish()
            self.stdout.write(self.style.SUCCESS('GeneralPage "index" created'))
        else:
            self.stdout.write('GeneralPage "index" already exists')
            
        if not site:
            site = Site.objects.create(
                hostname='localhost',
                port=80,
                is_default_site=True,
                root_page=index_page,
                site_name='Default'
            )
            self.stdout.write(self.style.SUCCESS('Created default Wagtail Site'))
        elif welcome_page and site.root_page_id == welcome_page.id:
            site.root_page = index_page
            site.save()
            self.stdout.write(self.style.SUCCESS('Site root updated to "index" page'))
        elif site.root_page_id != index_page.id:
            self.stdout.write('Site root page customized by admin, skipping update.')

        # Delete Wagtail's default Welcome page
        if welcome_page:
            welcome_page.delete()
            self.stdout.write(self.style.SUCCESS('Deleted default Wagtail Welcome page'))

        return site

    def init_name(self, site):
        settings_obj, created = MosqueSettings.objects.get_or_create(site=site)
        
        if created or not settings_obj.mosque_name:
            name = os.getenv("MASJID_NAME", "Masjid Name")
            settings_obj.mosque_name = name
            settings_obj.save()
            self.stdout.write(self.style.SUCCESS("MosqueSettings initialized"))
        else:
            self.stdout.write(self.style.SUCCESS("MosqueSettings already initialized with DB value"))
