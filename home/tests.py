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
