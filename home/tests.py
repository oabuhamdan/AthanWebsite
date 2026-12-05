import datetime
import os
import tempfile
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings
from wagtail.models import Site

from home.iqama import iqama_value
from home.models import DisplaySettings, HomeSettings, IqamaSettings, MosqueSettings
from home.models.settings import FajrIqamaDateRange


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class SiteTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        # Never let a test write uploads into the real ./media folder.
        super().setUpClass()
        media = tempfile.TemporaryDirectory()
        cls.addClassCleanup(media.cleanup)
        override = override_settings(MEDIA_ROOT=media.name)
        override.enable()
        cls.addClassCleanup(override.disable)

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


class InitSiteDefaultDbTests(TestCase):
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


class JsTimeLogicTests(TestCase):
    """Runs the real time_utils.js under node (skipped when node is not installed)."""

    @classmethod
    def setUpClass(cls):
        import shutil
        import subprocess
        import json
        super().setUpClass()
        cls.out = None
        node = shutil.which("node")
        if node:
            harness = os.path.join(os.path.dirname(__file__), "tests_js", "time_utils_harness.js")
            cls.out = json.loads(subprocess.run([node, harness], capture_output=True, text=True, check=True).stdout)

    def setUp(self):
        if self.out is None:
            self.skipTest("node is not installed")

    def test_countdown_label_follows_target(self):
        before, between, after = (self.out[k] for k in ("beforeAthan", "betweenAthanIqama", "afterIqama"))
        self.assertEqual((before["label"], before["featuredLabel"]), ("Next Athan", "Athan in:"))
        self.assertEqual((between["label"], between["featuredLabel"]), ("Next Iqama", "Iqama in:"))
        self.assertEqual(between["countdown"], "00:10:00")  # counts down to the iqama, matching the label
        self.assertEqual((after["label"], after["featuredLabel"]), ("Next Athan", "Athan in:"))
        self.assertEqual(after["countdown"], "07:20:00")  # counts down to the next athan

    def test_clock_12_24_and_ampm_label(self):
        self.assertEqual(self.out["afternoon12"]["clock"], '01:05:09<span class="ampm">PM</span>')
        self.assertEqual(self.out["afternoon12NoLabel"]["clock"], "01:05:09")
        self.assertEqual(self.out["afternoon12NoLabel"]["athan12"], "1:05")
        self.assertEqual(self.out["afternoon24"]["clock"], "13:05:09")
        self.assertEqual(self.out["afternoon24"]["athan24"], "13:05")


class CountdownMarkupTests(SiteTestCase):
    def test_every_theme_has_a_countdown_label_and_timer(self):
        display = DisplaySettings.for_site(self.site)
        for style in range(1, 7):
            display.template_choice = style
            display.save()
            html = self.client.get("/prayer-times/").content.decode()
            self.assertTrue("countdown-label" in html and ("to-next-athan" in html), style)
            if style in (1, 3, 5):
                self.assertIn('id="countdown-label"', html, style)
                self.assertIn('id="to-next-athan"', html, style)
            else:
                self.assertIn("countdown-label-featured", html, style)
                self.assertIn("to-next-athan-featured", html, style)


class JumaaToggleTests(SiteTestCase):
    def test_every_theme_honours_show_jumaa_times(self):
        call_command("init_site")
        for style in range(1, 7):
            display = DisplaySettings.for_site(self.site)
            display.template_choice = style
            display.show_ampm = True
            for shown in (True, False):
                display.show_jumaa_times = shown
                display.save()
                html = self.client.get("/prayer-times/").content.decode()
                self.assertEqual("Jumu" in html and "1:00" in html.replace(" ", ""), shown, (style, shown))

    def test_ampm_label_toggle_applies_to_jumaa(self):
        call_command("init_site")
        display = DisplaySettings.for_site(self.site)
        display.show_ampm = True
        for style in range(1, 7):
            display.template_choice = style
            display.show_ampm_label = True
            display.save()
            self.assertIn('<span class="ampm">PM</span>', self.client.get("/prayer-times/").content.decode(), style)
            display.show_ampm_label = False
            display.save()
            html = self.client.get("/prayer-times/").content.decode()
            self.assertNotIn('<span class="ampm">PM</span>', html, style)


class TickerTests(SiteTestCase):
    def test_ticker_only_rendered_with_items(self):
        display = DisplaySettings.for_site(self.site)
        for style in (2, 4, 6):
            display.template_choice = style
            display.ticker = []
            display.save()
            html = self.client.get("/prayer-times/").content.decode()
            self.assertNotIn("news-ticker", html, style)
            self.assertNotIn("ticker-content", html, style)
            display.ticker = [("text", "Hello ticker message")]
            display.save()
            html = self.client.get("/prayer-times/").content.decode()
            self.assertIn("Hello ticker message", html, style)


class ImageExpiryTests(SiteTestCase):
    def make_image(self, title, days, age_days):
        from wagtail.images.tests.utils import get_test_image_file
        from home.models import CustomImage
        image = CustomImage.objects.create(title=title, file=get_test_image_file(), expiry_days=days)
        CustomImage.objects.filter(pk=image.pk).update(
            created_at=image.created_at - datetime.timedelta(days=age_days))
        return CustomImage.objects.get(pk=image.pk)

    def test_expiry_validator_is_1_to_365(self):
        from django.core.exceptions import ValidationError
        from home.models import CustomImage
        field = CustomImage._meta.get_field("expiry_days")
        for bad in (-1, 0, 366):
            with self.assertRaises(ValidationError, msg=bad):
                field.run_validators(bad)
        for good in (1, 30, 365):
            field.run_validators(good)

    def test_title_defaults_to_file_name_and_form_has_only_file_and_expiry(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from wagtail.images.forms import get_image_form
        from wagtail.images.tests.utils import get_test_image_file
        from home.models import CustomImage
        self.assertEqual(CustomImage.admin_form_fields, ("file", "expiry_days"))
        form_class = get_image_form(CustomImage)
        self.assertEqual(set(form_class.base_fields) - {"collection"}, {"file", "expiry_days"})  # collection is hidden unless several exist
        self.assertTrue(form_class.base_fields["expiry_days"].required)
        upload = SimpleUploadedFile("minaret.png", get_test_image_file().file.getvalue(), content_type="image/png")
        form = form_class({"expiry_days": 10}, {"file": upload})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().title, "minaret.png")
        missing = form_class({}, {"file": SimpleUploadedFile("a.png", get_test_image_file().file.getvalue(), content_type="image/png")})
        self.assertFalse(missing.is_valid())  # expiry is mandatory
        self.assertIn("expiry_days", missing.errors)

    def test_admin_multiple_upload_sets_title_and_expiry(self):
        from django.contrib.auth import get_user_model
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.urls import reverse
        from wagtail.images.tests.utils import get_test_image_file
        from home.models import CustomImage
        get_user_model().objects.create_superuser("root", "r@example.com", "pw")
        self.client.login(username="root", password="pw")
        upload = SimpleUploadedFile("mosque-door.png", get_test_image_file().file.getvalue(), content_type="image/png")
        response = self.client.post(reverse("wagtailimages:add_multiple"), {"files[]": upload}, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(response.status_code, 200, response.content)
        data = response.json()
        self.assertTrue(data["success"])
        # step 2 of the uploader: the only thing asked is the expiry
        import re
        names = set(re.findall(r'name="(?:uploaded-image-\d+-)?([a-z_]+)"', data["form"])) - {"csrfmiddlewaretoken"}
        self.assertEqual(names, {"expiry_days"})
        for gone in ("tags", "description", "title"):
            self.assertNotIn(gone, names)
        url = reverse("wagtailimages:create_multiple_from_uploaded_image", args=(data["uploaded_file_id"],))
        bad = self.client.post(url, {"uploaded-image-%d-expiry_days" % data["uploaded_file_id"]: ""},
                               HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertFalse(bad.json()["success"])  # expiry is mandatory
        self.assertEqual(CustomImage.objects.count(), 0)
        ok = self.client.post(url, {"uploaded-image-%d-expiry_days" % data["uploaded_file_id"]: "45"},
                              HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertTrue(ok.json()["success"], ok.json())
        image = CustomImage.objects.get()
        self.assertEqual(image.expiry_days, 45)
        # title is the file name (storage may add a short suffix if the name is already taken)
        self.assertTrue(image.title.startswith("mosque-door") and image.title.endswith(".png"), image.title)
        self.assertEqual(image.title, os.path.basename(image.file.name))
        image.delete()

    def test_expired_image_not_in_api_and_not_in_screen(self):
        old = self.make_image("old", 5, 10)
        fresh = self.make_image("fresh", 5, 1)
        self.assertTrue(old.is_expired)
        self.assertFalse(fresh.is_expired)
        display = DisplaySettings.for_site(self.site)
        display.slideshow = [("image", old), ("image", fresh)]
        display.save()
        slides = self.client.get("/api/config/").json()["ads"]["slideshow"]
        self.assertEqual(len(slides), 1)
        for style in (2, 4, 6):
            display.template_choice = style
            display.save()
            html = self.client.get("/prayer-times/").content.decode()
            self.assertEqual(html.count('class="slideshow-image"'), 1, style)

    def test_cleanup_command_deletes_expired_files_only(self):
        from home.models import CustomImage
        old = self.make_image("old", 5, 10)
        fresh = self.make_image("fresh", 5, 1)
        forever = self.make_image("legacy-forever", -1, 1000)
        old_path = old.file.path
        fresh_path = fresh.file.path
        self.assertTrue(os.path.exists(old_path))
        try:
            call_command("cleanup_expired_images")
            self.assertFalse(CustomImage.objects.filter(pk=old.pk).exists())
            self.assertFalse(os.path.exists(old_path))
            self.assertTrue(CustomImage.objects.filter(pk=fresh.pk).exists())
            self.assertTrue(os.path.exists(fresh_path))
            self.assertTrue(CustomImage.objects.filter(pk=forever.pk).exists())
        finally:
            for image in CustomImage.objects.all():
                image.delete()


class IqamaCsvTests(SiteTestCase):
    HEADER = "prayer,from,to,time\n"

    def upload(self, text):
        from django.core.files.base import ContentFile
        s = IqamaSettings.for_site(self.site)
        s.csv_upload.save("ranges.csv", ContentFile(text.encode()), save=False)
        s.save()
        return IqamaSettings.objects.get(pk=s.pk)

    def test_import_maps_codes_to_prayers(self):
        s = self.upload(self.HEADER + "1,01-01-2026,31-01-2026,06:15\n2,01-01-2026,31-01-2026,13:30\n"
                        "3,01-01-2026,31-01-2026,16:45\n4,01-01-2026,31-01-2026,17:30\n5,01-01-2026,31-01-2026,19:30\n")
        got = {k: getattr(s, f"{k}_date_ranges").get() for k in ("fajr", "dhuhr", "asr", "maghrib", "isha")}
        self.assertEqual(got["fajr"].time, datetime.time(6, 15))
        self.assertEqual(got["isha"].time, datetime.time(19, 30))
        self.assertEqual(got["fajr"].start_date, datetime.date(2026, 1, 1))
        self.assertEqual(got["fajr"].end_date, datetime.date(2026, 1, 31))
        self.assertEqual(got["dhuhr"].time, datetime.time(13, 30))
        self.assertEqual(got["asr"].time, datetime.time(16, 45))
        self.assertEqual(got["maghrib"].time, datetime.time(17, 30))
        self.assertFalse(s.csv_upload)  # the uploaded file is consumed

    def test_import_replaces_existing_ranges_and_range_wins(self):
        s = IqamaSettings.for_site(self.site)
        s.fajr_iqama_time = datetime.time(6, 0)
        s.save()
        FajrIqamaDateRange.objects.create(setting=s, start_date=datetime.date(2026, 5, 1),
                                          end_date=datetime.date(2026, 5, 2), time=datetime.time(4, 0))
        s = self.upload(self.HEADER + "1,01-01-2026,31-01-2026,06:15\n")
        self.assertEqual(s.fajr_date_ranges.count(), 1)
        self.assertEqual(iqama_value(s, "Fajr", datetime.date(2026, 1, 5)), "06:15")
        self.assertEqual(iqama_value(s, "Fajr", datetime.date(2026, 2, 5)), "06:00")  # falls back to fixed time

    def test_parser_collects_per_row_errors(self):
        from home.iqama_csv import parse_iqama_csv
        rows, errors = parse_iqama_csv(
            "Prayer, From, To, Time\n1,01-01-2026,31-01-2026,06:15\n9,01-01-2026,31-01-2026,06:15\n"
            "2,32-01-2026,31-01-2026,13:00\n3,05-01-2026,01-01-2026,16:00\n4,01-01-2026,02-01-2026,25:99\n\n"
            "5,01-01-2026,31-01-2026,19:30\n")
        self.assertEqual([r[0] for r in rows], ["fajr", "isha"])
        self.assertEqual(len(errors), 4)
        self.assertTrue(errors[0].startswith("Line 3"))
        _, errors = parse_iqama_csv("a,b,c\n1,2,3\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("prayer,from,to,time", errors[0])

    def test_bad_file_does_not_crash_or_wipe_existing_ranges(self):
        s = IqamaSettings.for_site(self.site)
        FajrIqamaDateRange.objects.create(setting=s, start_date=datetime.date(2026, 5, 1),
                                          end_date=datetime.date(2026, 5, 2), time=datetime.time(4, 0))
        s = self.upload(self.HEADER + "1,not-a-date,31-01-2026,06:15\n")
        self.assertEqual(s.fajr_date_ranges.count(), 1)

    def test_admin_form_shows_row_errors(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.forms import modelform_factory
        s = IqamaSettings.for_site(self.site)
        form_class = modelform_factory(IqamaSettings, fields=["csv_upload"])
        bad = SimpleUploadedFile("r.csv", (self.HEADER + "1,01-01-2026,31-01-2026,06:15\n7,01-01-2026,31-01-2026,06:15\n").encode())
        form = form_class({}, {"csv_upload": bad}, instance=s)
        self.assertFalse(form.is_valid())
        self.assertIn("Line 3", " ".join(form.errors["csv_upload"]))
        good = SimpleUploadedFile("r.csv", (self.HEADER + "1,01-01-2026,31-01-2026,06:15\n").encode())
        self.assertTrue(form_class({}, {"csv_upload": good}, instance=s).is_valid())

    def test_template_download_and_link(self):
        response = self.client.get("/iqama-template.csv")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.content.decode().startswith("prayer,from,to,time"))
        self.assertIn("attachment", response["Content-Disposition"])
        from home.iqama_csv import TEMPLATE_CSV, parse_iqama_csv
        rows, errors = parse_iqama_csv(TEMPLATE_CSV)
        self.assertEqual((len(rows), errors), (2, []))
        from django.contrib.auth import get_user_model
        get_user_model().objects.create_superuser("root", "r@example.com", "pw")
        self.client.login(username="root", password="pw")
        page = self.client.get(f"/admin/settings/home/iqamasettings/{self.site.pk}/")
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, 'href="/iqama-template.csv"')

    def test_priority_all_prayers_and_boundaries(self):
        s = IqamaSettings.for_site(self.site)
        s.isha_date_ranges.create(start_date=datetime.date(2026, 1, 1), end_date=datetime.date(2026, 1, 10),
                                  time=datetime.time(20, 0))
        self.assertEqual(iqama_value(s, "Isha", datetime.date(2026, 1, 1)), "20:00")
        self.assertEqual(iqama_value(s, "Isha", datetime.date(2026, 1, 10)), "20:00")
        self.assertEqual(iqama_value(s, "Isha", datetime.date(2026, 1, 11)), s.isha_iqama_after)


class IqamaCsvEdgeCaseTests(TestCase):
    def test_semicolon_bom_crlf_seconds_and_blank_lines(self):
        from home.iqama_csv import parse_iqama_csv
        rows, errors = parse_iqama_csv(b"\xef\xbb\xbfprayer;from;to;time\r\n\r\n1;01-01-2026;31-01-2026;6:05\r\n5;01/02/2026;28/02/2026;19:30:00\r\n")
        self.assertEqual(errors, [])
        self.assertEqual([r[3] for r in rows], [datetime.time(6, 5), datetime.time(19, 30)])

    def test_unreadable_and_empty_files_give_errors_not_exceptions(self):
        from home.iqama_csv import parse_iqama_csv
        for raw in (b"prayer,from,to,time\n", b"", b"\xff\xfe\x00bad", b"prayer,from,to,time\n1," + b"x" * 200000 + b",a,b\n"):
            rows, errors = parse_iqama_csv(raw)
            self.assertEqual(rows, [], raw[:20])
            self.assertTrue(errors, raw[:20])


class IqamaCsvAdminPostTests(SiteTestCase):
    """The real admin edit form: a bad file is rejected, a good file replaces the ranges."""

    def post(self, upload):
        import re
        url = f"/admin/settings/home/iqamasettings/{self.site.pk}/"
        html = self.client.get(url).content.decode()
        data = {}
        for tag in re.findall(r"<input[^>]*>", html):
            name = re.search(r'name="([^"]+)"', tag)
            value = re.search(r'value="([^"]*)"', tag)
            if name and "file" not in tag and "checkbox" not in tag:
                data[name.group(1)] = value.group(1) if value else ""
        return self.client.post(url, {**data, "csv_upload": upload})

    def test_bad_then_good_file(self):
        from django.conf import settings
        from django.contrib.auth import get_user_model
        from django.core.files.uploadedfile import SimpleUploadedFile
        get_user_model().objects.create_superuser("root", "r@example.com", "pw")
        self.client.login(username="root", password="pw")
        setting = IqamaSettings.for_site(self.site)
        FajrIqamaDateRange.objects.create(setting=setting, start_date=datetime.date(2026, 5, 1),
                                          end_date=datetime.date(2026, 5, 2), time=datetime.time(4, 0))
        bad = self.post(SimpleUploadedFile("r.csv", b"prayer,from,to,time\n9,01-01-2026,31-01-2026,06:15\n"))
        self.assertEqual(bad.status_code, 200)  # form redisplayed with the error
        self.assertContains(bad, "Line 2")
        self.assertEqual([r.time for r in FajrIqamaDateRange.objects.all()], [datetime.time(4, 0)])
        good = self.post(SimpleUploadedFile("r.csv", b"prayer,from,to,time\n1,01-01-2026,31-01-2026,06:15\n5,01-01-2026,31-01-2026,19:30\n"))
        self.assertEqual(good.status_code, 302)
        setting = IqamaSettings.objects.get(pk=setting.pk)
        self.assertEqual([r.time for r in setting.fajr_date_ranges.all()], [datetime.time(6, 15)])
        self.assertEqual(setting.isha_date_ranges.count(), 1)
        self.assertFalse(setting.csv_upload)
        csv_dir = os.path.join(settings.MEDIA_ROOT, "csvs")
        self.assertEqual(os.listdir(csv_dir) if os.path.isdir(csv_dir) else [], [])  # uploaded file removed
