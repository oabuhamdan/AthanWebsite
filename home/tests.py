import datetime
import os
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings
from wagtail.models import Site

from home.iqama import iqama_value
from home.models import DisplaySettings, HomeSettings, IqamaSettings, MosqueSettings


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class SiteTestCase(TestCase):
    def setUp(self):
        self.site = Site.objects.get(is_default_site=True)


class ConfigApiTests(SiteTestCase):
    def test_api_returns_all_sections(self):
        data = self.client.get("/api/config/").json()
        for key in ("mosque", "general", "post_prayer", "jumaa_times", "ads", "fonts", "prayers"):
            self.assertIn(key, data)
        self.assertEqual([p["name"] for p in data["prayers"]],
                         ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"])

    def test_api_reflects_admin_changes(self):
        display = DisplaySettings.for_site(self.site)
        display.show_ampm = True
        display.save()
        self.assertTrue(self.client.get("/api/config/").json()["general"]["show_ampm"])


class PageTests(SiteTestCase):
    def test_home(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_every_theme_renders(self):
        display = DisplaySettings.for_site(self.site)
        for style in range(1, 7):
            display.template_choice = style
            display.save()
            response = self.client.get("/prayer-times/")
            self.assertEqual(response.status_code, 200, style)
            self.assertContains(response, "prayer-card")


class HomeBlocksTests(SiteTestCase):
    def _body(self):
        from wagtail.images.tests.utils import get_test_image_file
        from wagtail.images.models import Image
        image = Image.objects.create(title="t", file=get_test_image_file())
        return [
            {"type": "banner", "value": {"heading": "Banner Heading", "subheading": "Banner Sub",
                                         "image": image.pk, "button_text": "Go", "button_url": "https://example.com/b"}},
            {"type": "announcement", "value": {"title": "Announce Title", "body": "<p>Announce body</p>",
                                               "date": "2026-01-02", "urgency": "urgent"}},
            {"type": "rich_text", "value": "<h2>Rich Heading</h2><p>Rich text</p>"},
            {"type": "image", "value": image.pk},
            {"type": "gallery", "value": {"heading": "Gallery Heading", "images": [image.pk, image.pk]}},
            {"type": "call_to_action", "value": {"heading": "CTA Heading", "description": "CTA desc",
                                                 "button_text": "Donate", "button_url": "https://example.com/d"}},
            {"type": "card_row", "value": [{"title": "Card One", "body": "<p>x</p>", "image": image.pk,
                                            "link_url": "https://example.com/c"}]},
            {"type": "spacer", "value": {"height": "large"}},
            {"type": "prayer_widget", "value": {"heading": "Today's Prayers"}},
            {"type": "raw_html", "value": "<div id='raw-marker'>raw</div>"},
        ]

    def test_every_block_type_renders(self):
        import json
        home = HomeSettings.for_site(self.site)
        home.body = json.dumps(self._body())
        home.save()
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        for text in ("Banner Heading", "Announce Title", "Rich Heading", "Gallery Heading", "CTA Heading",
                     "Card One", "hp-spacer-large", "raw-marker", "Today&#x27;s Prayers",
                     'data-widget="prayer-times"', "js/prayer_widget.js"):
            self.assertContains(response, text)
        for prayer in ("Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"):
            self.assertContains(response, f'data-prayer="{prayer}"')
        self.assertContains(response, "w-athan")
        self.assertContains(response, "w-iqama")

    def test_empty_state_and_default_nav_link(self):
        response = self.client.get("/")
        self.assertContains(response, "hp-empty")
        self.assertContains(response, 'href="/prayer-times/"')

    def test_contrast_filter(self):
        from home.templatetags.filters import contrast_color
        self.assertEqual(contrast_color("#000000"), "#ffffff")
        self.assertEqual(contrast_color("#ffffff"), "#111827")
        self.assertEqual(contrast_color("zzz"), "#ffffff")


class IqamaPriorityTests(SiteTestCase):
    def test_range_beats_fixed_beats_minutes(self):
        s = IqamaSettings.for_site(self.site)
        s.fajr_iqama_after = 20
        s.save()
        today = datetime.date(2026, 1, 10)
        self.assertEqual(iqama_value(s, "Fajr", today), 20)
        s.fajr_iqama_time = datetime.time(6, 0)
        s.save()
        self.assertEqual(iqama_value(s, "Fajr", today), "06:00")
        s.fajr_date_ranges.create(start_date=datetime.date(2026, 1, 1),
                                  end_date=datetime.date(2026, 1, 31), time=datetime.time(5, 45))
        self.assertEqual(iqama_value(s, "Fajr", today), "05:45")


class InitSiteTests(SiteTestCase):
    def test_restart_does_not_reset_mosque_name(self):
        mosque = MosqueSettings.for_site(self.site)
        mosque.mosque_name = "Edited Name"
        mosque.save()
        with mock.patch.dict(os.environ, {"MASJID_NAME": "From Env"}):
            call_command("init_site")
        mosque.refresh_from_db()
        self.assertEqual(mosque.mosque_name, "Edited Name")

    def test_env_name_seeds_new_site(self):
        MosqueSettings.objects.filter(site=self.site).delete()
        with mock.patch.dict(os.environ, {"MASJID_NAME": "Seeded"}):
            call_command("init_site")
        self.assertEqual(MosqueSettings.objects.get(site=self.site).mosque_name, "Seeded")
        self.assertTrue(HomeSettings.objects.filter(site=self.site).exists())


class InitSiteSeedTests(SiteTestCase):
    def test_seeds_home_jumaa_and_colours(self):
        from home.models import JumaaSettings
        call_command("init_site")
        home = HomeSettings.for_site(self.site)
        self.assertEqual([b.block_type for b in home.body], ["banner", "announcement", "prayer_widget"])
        self.assertIn(MosqueSettings.for_site(self.site).mosque_name, home.body[0].value["heading"])
        times = list(JumaaSettings.for_site(self.site).jumaa_times.all())
        self.assertEqual([(t.label, t.time) for t in times], [("Jumu'ah", datetime.time(13, 0))])
        mosque = MosqueSettings.for_site(self.site)
        self.assertEqual((mosque.main_color, mosque.secondary_color), ("#1b4332", "#52b788"))
        response = self.client.get("/")
        self.assertContains(response, "Welcome to")

    def test_second_run_changes_nothing(self):
        from home.models import JumaaSettings
        call_command("init_site")
        body = HomeSettings.objects.get(site=self.site).body.get_prep_value()
        call_command("init_site")
        self.assertEqual(HomeSettings.objects.get(site=self.site).body.get_prep_value(), body)
        self.assertEqual(JumaaSettings.for_site(self.site).jumaa_times.count(), 1)

    def test_edits_survive_rerun(self):
        from home.models import JumaaSettings
        from home.models.jumaa import JumaaItems
        call_command("init_site")
        home = HomeSettings.for_site(self.site)
        home.body = [("rich_text", "<p>Edited</p>")]
        home.save()
        jumaa = JumaaSettings.for_site(self.site)
        jumaa.jumaa_times.clear()
        jumaa.jumaa_times.add(JumaaItems(label="Second", time=datetime.time(14, 0)))
        jumaa.save()
        mosque = MosqueSettings.for_site(self.site)
        mosque.mosque_name = "Edited Name"
        mosque.main_color = "#123456"
        mosque.save()
        call_command("init_site")
        home = HomeSettings.for_site(self.site)
        self.assertEqual([b.block_type for b in home.body], ["rich_text"])
        self.assertEqual([t.label for t in JumaaSettings.for_site(self.site).jumaa_times.all()], ["Second"])
        mosque = MosqueSettings.for_site(self.site)
        self.assertEqual((mosque.mosque_name, mosque.main_color), ("Edited Name", "#123456"))


class JumaaClockTests(SiteTestCase):
    def test_jumaa_time_respects_clock_setting(self):
        from home.models import JumaaSettings
        from home.models.jumaa import JumaaItems
        call_command("init_site")
        for style in range(1, 7):
            for ampm, expected in ((False, "13:00"), (True, "1:00")):
                display = DisplaySettings.for_site(self.site)
                display.template_choice = style
                display.show_ampm = ampm
                display.save()
                html = self.client.get("/prayer-times/").content.decode()
                self.assertIn(expected, html, (style, ampm))
                if not ampm:
                    self.assertNotIn(">1:00<", html.replace(" ", ""), (style, ampm))


class AdminSetupTests(SiteTestCase):
    def setUp(self):
        super().setUp()
        from django.contrib.auth import get_user_model
        self.admin = get_user_model().objects.create_superuser("admin", "a@example.com", "pw")
        self.client.force_login(self.admin)

    def _items(self):
        from home.admin_setup import setup_checklist
        return {i["title"]: i["done"] for i in setup_checklist(self.site)}

    def test_dashboard_renders_checklist_and_links(self):
        response = self.client.get("/admin/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Mosque Setup")
        self.assertContains(response, "Iqama times")
        self.assertContains(response, "/admin/settings/home/mosquesettings/")
        self.assertContains(response, "View home page")
        self.assertContains(response, "View prayer screen")
        self.assertNotContains(response, "Search all pages")
        self.assertNotContains(response, "Recently edited")

    def test_fresh_site_is_mostly_todo(self):
        items = self._items()
        self.assertFalse(items["Mosque name and logo"])
        self.assertFalse(items["Iqama times"])
        self.assertFalse(items["Mosque colours"])
        self.assertFalse(items["Home page content"])
        self.assertFalse(items["City and country"])  # untouched Arlington/USA default

    def test_city_done_once_changed(self):
        mosque = MosqueSettings.for_site(self.site)
        mosque.city = "Dallas"
        mosque.save()
        self.assertTrue(self._items()["City and country"])

    def test_checklist_reflects_settings(self):
        mosque = MosqueSettings.for_site(self.site)
        mosque.mosque_name = "Masjid Test"
        mosque.main_color = "#112233"
        mosque.save()
        iqama = IqamaSettings.for_site(self.site)
        iqama.fajr_iqama_time = datetime.time(6, 0)
        iqama.save()
        items = self._items()
        self.assertTrue(items["Mosque colours"])
        self.assertTrue(items["Iqama times"])
        self.assertFalse(items["Mosque name and logo"])  # still no logo
        response = self.client.get("/admin/")
        self.assertContains(response, 'data-done="true"')

    def test_menu_is_grouped_and_plain(self):
        from wagtail.admin.menu import admin_menu, settings_menu
        request = self.client.get("/admin/").wsgi_request
        top = [i.name for i in admin_menu.menu_items_for_request(request)]
        self.assertEqual(top, ["settings", "images"])
        labels = {i.name: i.label for i in admin_menu.menu_items_for_request(request)}
        self.assertEqual(labels["settings"], "Mosque Setup")
        sub = [i.label for i in settings_menu.menu_items_for_request(request)]
        self.assertEqual(sub, ["Mosque & Location", "Prayer Times & Iqama", "Jumu'ah",
                               "Screen Display", "Home Page", "Website Layout"])

    def test_settings_screens_open(self):
        for model in ("mosquesettings", "iqamasettings", "jumaasettings",
                      "displaysettings", "homesettings", "layoutsettings"):
            response = self.client.get(f"/admin/settings/home/{model}/", follow=True)
            self.assertEqual(response.status_code, 200, model)


class InitSiteTests(TestCase):
    """init_site / Site resolution must work with only Wagtail's stock Welcome page."""

    def test_init_site_on_default_wagtail_db(self):
        from wagtail.models import Page
        site = Site.objects.get(is_default_site=True)
        self.assertEqual(type(site.root_page), Page)  # plain page, no legacy model
        call_command("init_site", verbosity=0)
        call_command("init_site", verbosity=0)  # idempotent
        self.assertEqual(Site.objects.count(), 1)
        self.assertTrue(MosqueSettings.objects.filter(site=site).exists())
        self.assertGreater(len(HomeSettings.for_site(site).body), 0)

    def test_init_site_creates_site_when_missing(self):
        from wagtail.models import Page
        Site.objects.all().delete()
        call_command("init_site", verbosity=0)
        site = Site.objects.get()
        self.assertTrue(site.is_default_site)
        self.assertIsNotNone(site.root_page_id)
        self.assertTrue(Page.objects.filter(pk=site.root_page_id).exists())

    def test_find_for_request(self):
        from django.test import RequestFactory
        site = Site.objects.get(is_default_site=True)
        request = RequestFactory().get("/", HTTP_HOST="localhost")
        self.assertEqual(Site.find_for_request(request), site)
        request = RequestFactory().get("/", HTTP_HOST="unknown.example")
        self.assertEqual(Site.find_for_request(request), site)  # falls back to the default site

    def test_no_legacy_models(self):
        from django.apps import apps
        names = {m.__name__ for m in apps.get_app_config("home").get_models()}
        self.assertFalse(names & {"PrayerTimesPage", "GeneralPage", "SiteRootPage", "PrayerSettingsPrayerTimesPage"})


class SlideshowCleanupTests(SiteTestCase):
    """Photos removed from the slideshow are deleted, unless something else still uses them."""

    def make_image(self, title):
        from wagtail.images.tests.utils import get_test_image_file
        from home.models import CustomImage
        return CustomImage.objects.create(title=title, file=get_test_image_file())

    def set_slideshow(self, display, *images):
        display.slideshow = [("image", img) for img in images]
        display.save()

    def test_removed_image_is_deleted_kept_image_survives(self):
        from home.models import CustomImage
        a, b = self.make_image("a"), self.make_image("b")
        display = DisplaySettings.for_site(self.site)
        self.set_slideshow(display, a, b)
        self.assertEqual(CustomImage.objects.count(), 2)
        self.set_slideshow(DisplaySettings.for_site(self.site), b)
        self.assertFalse(CustomImage.objects.filter(pk=a.pk).exists())
        self.assertTrue(CustomImage.objects.filter(pk=b.pk).exists())

    def test_image_used_elsewhere_is_kept(self):
        from home.models import CustomImage
        logo, banner, other = self.make_image("logo"), self.make_image("banner"), self.make_image("gallery")
        mosque = MosqueSettings.for_site(self.site)
        mosque.logo = logo
        mosque.save()
        home = HomeSettings.for_site(self.site)
        home.body = [
            ("banner", {"heading": "t", "image": banner}),
            ("gallery", {"heading": "g", "images": [other]}),
        ]
        home.save()
        display = DisplaySettings.for_site(self.site)
        self.set_slideshow(display, logo, banner, other)
        self.set_slideshow(DisplaySettings.for_site(self.site))
        self.assertEqual(CustomImage.objects.count(), 3)

    def test_saving_without_changes_deletes_nothing(self):
        from home.models import CustomImage
        a = self.make_image("a")
        display = DisplaySettings.for_site(self.site)
        self.set_slideshow(display, a)
        display = DisplaySettings.for_site(self.site)
        display.show_ampm = True
        display.save()
        self.assertTrue(CustomImage.objects.filter(pk=a.pk).exists())
