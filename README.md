# Athan Mosque Portal

A robust, highly customizable digital signage and prayer times portal built with Django and Wagtail CMS. Designed specifically for mosques, it provides dynamic UI scaling, slideshow capabilities, customizable prayer configurations, and automated administration tasks.

## Key Features

- **Dynamic Theme Architecture**: Comes pre-configured with 6 distinct, fully-responsive digital signage styles.
- **Categorized Iqamah Management**: Manage Iqamah date ranges distinctly for Fajr, Dhuhr, Asr, Maghrib, and Isha via Wagtail's admin UI, with automated CSV parsing.
- **Global Font Scaling**: Administrators can adjust font sizes for labels, headers, time values, and footers universally across all templates using scaling multipliers (from 1 to 10).
- **Automated Image Lifecycle**: Uploaded custom images enforce a strict lifespan (1 to 180 days) and are automatically pruned from the database and filesystem upon expiration.
- **Two fixed pages, no page tree**: `/` is the home page and `/prayer-times/` is the themed display. Everything is edited under *Settings* in the admin (Mosque, Prayer Times Screen, Home Page, Iqama, Jumu'ah, Layout). Older installs that used a Wagtail page tree (`PrayerTimesPage`, `GeneralPage`) are converted automatically by migration `0023`: their data was copied to the settings earlier, the legacy pages are removed, and the Site's root page is kept as a plain placeholder page (Wagtail requires every Site to have one).
- **JSON config API**: `/api/config/` returns every setting the prayer screen needs; the screen's JavaScript reads it on load.

## Prerequisites

- Python 3.10+
- Django 5.x
- Wagtail 6.x
- SQLite (Default) or PostgreSQL

## Setup & Installation

1. **Clone the repository and enter the directory**:
   ```bash
   git clone <repo-url>
   cd AthanWebsite
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the Application**:
   Run the following command. This automatically collects static files, applies database migrations, ensures the default site and its settings exist, and creates a superuser (if environment variables are present).
   ```bash
   ./start.sh
   ```

5. **Run the Development Server**:
   ```bash
   python manage.py runserver
   ```
   Navigate to `http://127.0.0.1:8000/admin` to access the Wagtail interface.

## Management Commands

- `python manage.py init_site`: Creates the default Wagtail `Site` (rooted on a plain placeholder page) and settings if missing. It never overwrites values edited in the admin. This is automatically run on application startup.
- `python manage.py cleanup_expired_images`: Sweeps the database for any uploaded `CustomImage` instances that have crossed their configured dynamic expiration window (upload date + expiry days) and deletes them from the filesystem.

## Environment Variables

- `MASJID_NAME`: The default name of the mosque populated on initialization (Default: "Masjid Name").
- `DJANGO_SECRET_KEY`: Keep this stable so admin sessions survive restarts (the Ansible playbook derives one).
- `ALLOWED_HOSTS`: Comma-separated domains served by this instance.
- `DJANGO_SETTINGS_MODULE`: Set to `AthanWebsite.settings.production` or `AthanWebsite.settings.dev`.

## Deploying a mosque on its own domain

Each mosque points a domain or subdomain (DNS A record) at the VPS IP, then you run once per mosque:

```bash
ansible-playbook deploy_website_ansible.yml \
  -e domain=prayers.example-mosque.org -e username=admin -e password=CHANGE_ME \
  -e app_port=8101 -e masjid_name="Example Mosque" -e build_image=true
```

Pick a unique `app_port` per mosque. The playbook builds the image, runs an isolated container (own SQLite DB, media and static dirs under `/var/www/masjid`), obtains a Let's Encrypt certificate for the domain, writes the nginx config and schedules the daily expired-image cleanup. Requires nginx, certbot, Docker and the `community.docker` Ansible collection on the server.

## Tests

```bash
DJANGO_SETTINGS_MODULE=AthanWebsite.settings.dev python manage.py test home
```
