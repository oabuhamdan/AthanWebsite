# Athan Mosque Portal

A customizable prayer-times portal for mosques, built with Django and Wagtail. It serves two fixed public pages and a guided admin, so a mosque can run it without knowing Wagtail.

## What it serves

- `/` - the **home page**: navbar, optional sidebar, footer and a body built from blocks (Banner, Announcement, Call to Action, Prayer Times Widget, Spacer, Card, Image Gallery). The Prayer Times Widget is a grid of 5 cards (Athan + Iqama). A fresh install is seeded with welcome content and the widget. It is themed by the mosque colours.
- `/prayer-times/` - the **themed prayer screen** (6 responsive styles, themes 5 and 6 are mobile friendly): countdown that switches between athan and iqama, 12/24-hour toggle, Jumu'ah times, athan/iqama popups, blank screen and athkar after prayers, slideshow and a scrolling ticker (hidden when empty).
- `/api/config/` - JSON with every setting the prayer screen needs (mosque, general, post_prayer, jumaa_times, ads, fonts, prayers). The screen's JavaScript reads it on load.
- `/iqama-template.csv` - template for the iqama CSV import.
- `/admin/` - the Wagtail admin (menu titled "Mosque Setup"). There is no page tree; the Pages explorer is hidden.

## Admin

The admin opens on a **setup checklist** (dashboard) with five items that link to the right screen: mosque name and logo, city and country, iqama times, mosque colours, home page content. Items still on their default value show as "To do".

Settings screens (menu "Mosque Setup" > Settings, plus Images):

| Screen | What it controls |
|---|---|
| Mosque & Location | Name, logo, colours, city/country, calculation method and per-prayer tuning, labels, athan/iqama audio, post-prayer blank screen and athkar |
| Prayer Times & Iqama | Fixed iqama time or minutes after athan per prayer, date-range iqama per prayer, CSV import |
| Jumu'ah | Jumu'ah times (respects the 12/24h setting) |
| Screen Display | Theme, AM/PM, popups, slideshow and its speed, scrolling ticker and its speed, font size multipliers (1 to 10) |
| Home Page | The home page blocks |
| Website Layout | Navbar links, sidebar widgets, footer links |
| Images | Slideshow images: file plus required expiry (1 to 365 days); the title is the file name |

Uploaded slideshow images expire after their chosen number of days and are removed by `cleanup_expired_images` (see below).

### Iqama CSV import

On *Prayer Times & Iqama*, upload a CSV with columns `prayer,from,to,time`: prayer 1=Fajr, 2=Dhuhr, 3=Asr, 4=Maghrib, 5=Isha; `from`/`to` as `DD-MM-YYYY`; `time` as `HH:MM`. Every line must be valid or nothing is imported, and a successful import replaces all existing date ranges. Download the template from `/iqama-template.csv` (also linked in the admin).

## Local development

Python 3.10+ (the Docker image uses 3.12); SQLite by default.

```bash
git clone <repo-url> && cd AthanWebsite
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
export DJANGO_SETTINGS_MODULE=AthanWebsite.settings.dev
python manage.py migrate
python manage.py init_site          # seeds the site, settings and home page
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/` and `http://127.0.0.1:8000/admin/`. The dev settings serve static and media files from `runserver`.

## Docker

`start.sh` is the container entrypoint: `collectstatic`, `migrate`, `init_site`, `createsuperuser --noinput` (if the `DJANGO_SUPERUSER_*` variables are set), then gunicorn on port 8000. Existing databases (including ones from the old page-tree version, migration `0023` converts them) are migrated in place and never reseeded or overwritten; settings edited in the admin survive restarts.

```bash
docker build -t masjidy .
touch db.sqlite3
docker run -d --name masjid \
  -e DJANGO_SUPERUSER_USERNAME=admin -e DJANGO_SUPERUSER_EMAIL=admin@example.org \
  -e DJANGO_SUPERUSER_PASSWORD=CHANGE_ME \
  -e MASJID_NAME="Example Mosque" -e ALLOWED_HOSTS=localhost \
  -e DJANGO_SECRET_KEY=$(openssl rand -hex 32) \
  -v "$PWD/db.sqlite3:/app/db.sqlite3" -v "$PWD/media:/app/media" \
  -p 8000:8000 masjidy
```

Gunicorn does **not** serve `/static/` or `/media/` (production settings have DEBUG off). In production nginx serves them from the mounted directories; for a quick local run use the dev server above instead.

### Environment variables

- `DJANGO_SETTINGS_MODULE`: `AthanWebsite.settings.production` (default in the container) or `AthanWebsite.settings.dev`.
- `ALLOWED_HOSTS`: comma-separated domains served by the instance (`localhost`/`127.0.0.1` are always allowed). Each also becomes an `https://` CSRF trusted origin. Unknown hosts get HTTP 400.
- `DJANGO_SECRET_KEY`: keep it stable so sessions survive restarts (the Ansible playbook generates and persists one).
- `MASJID_NAME`: mosque name used when the settings are first created.
- `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD`: create the admin user on startup.

## Management commands

- `python manage.py init_site`: creates the default Wagtail `Site` (rooted on a plain placeholder page, which Wagtail requires) and any missing settings/home content. It never overwrites values edited in the admin; it runs on every container start.
- `python manage.py cleanup_expired_images`: deletes slideshow images past their expiry (upload date + expiry days), including the files.

## Deployment

One mosque per domain on a VPS with nginx, Let's Encrypt and Docker, driven by `deploy_website_ansible.yml`. See [docs/DEPLOY.md](docs/DEPLOY.md). The playbook has only been syntax-checked, not run against a real server.

## Tests

```bash
DJANGO_SETTINGS_MODULE=AthanWebsite.settings.dev python manage.py test home
```

Includes Django tests for the models, admin screens, API, CSV import and home page, plus a test that runs `home/static/js/time_utils.js` under **node** via `home/tests_js/time_utils_harness.js` (skipped if `node` is not installed).
