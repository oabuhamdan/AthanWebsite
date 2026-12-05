from django.utils import timezone

PRAYERS_WITH_RANGES = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]


def iqama_value(iqama_settings, prayer_name, today=None):
    """Return "HH:MM" (fixed time) or a minutes-after-athan int/None for a prayer.

    Priority: active date range > fixed time > minutes after athan.
    """
    today = today or timezone.localdate()
    key = prayer_name.lower()
    if prayer_name in PRAYERS_WITH_RANGES:
        active = getattr(iqama_settings, f"{key}_date_ranges").filter(
            start_date__lte=today, end_date__gte=today).first()
        if active:
            return active.time.strftime("%H:%M")
    fixed = getattr(iqama_settings, f"{key}_iqama_time", None)
    if fixed:
        return fixed.strftime("%H:%M")
    return getattr(iqama_settings, f"{key}_iqama_after", None)
