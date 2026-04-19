# Athan Mosque Portal

A robust, highly customizable digital signage and prayer times portal built with Django and Wagtail CMS. Designed specifically for mosques, it provides dynamic UI scaling, slideshow capabilities, customizable prayer configurations, and automated administration tasks.

## Key Features

- **Dynamic Theme Architecture**: Comes pre-configured with 6 distinct, fully-responsive digital signage styles.
- **Categorized Iqamah Management**: Manage Iqamah date ranges distinctly for Fajr, Dhuhr, Asr, Maghrib, and Isha via Wagtail's admin UI, with automated CSV parsing.
- **Global Font Scaling**: Administrators can adjust font sizes for labels, headers, time values, and footers universally across all templates using scaling multipliers (from 1 to 10).
- **Automated Image Lifecycle**: Uploaded custom images enforce a strict lifespan (1 to 180 days) and are automatically pruned from the database and filesystem upon expiration.
- **Custom Site Routing**: Ensures that pages are built using a clean structure. Only `GeneralPage` and `PrayerTimesPage` instances can be nested contextually.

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
   Run the following command. This automatically collects static files, applies database migrations, creates the default site routing page (`index`), and creates a superuser (if environment variables are present).
   ```bash
   ./start.sh
   ```

5. **Run the Development Server**:
   ```bash
   python manage.py runserver
   ```
   Navigate to `http://127.0.0.1:8000/admin` to access the Wagtail interface.

## Management Commands

- `python manage.py init_site`: Safely initializes the default Wagtail `Site` and absolute root `index` page if they are missing. This is automatically run on application startup.
- `python manage.py cleanup_expired_images`: Sweeps the database for any uploaded `CustomImage` instances that have crossed their configured dynamic expiration window (upload date + expiry days) and deletes them from the filesystem.

## Environment Variables

- `MASJID_NAME`: The default name of the mosque populated on initialization (Default: "Masjid Name").
- `DJANGO_SETTINGS_MODULE`: Set to `AthanWebsite.settings.production` or `AthanWebsite.settings.dev`.
