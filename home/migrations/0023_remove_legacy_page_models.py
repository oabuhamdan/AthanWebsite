from django.db import migrations

LEGACY_PAGE_MODELS = ["GeneralPage", "PrayerTimesPage", "SiteRootPage"]
LEGACY_CONTENT_TYPES = ["generalpage", "prayertimespage", "siterootpage", "prayersettingsprayertimespage"]


def _optional_model(apps, app_label, name):
    try:
        return apps.get_model(app_label, name)
    except LookupError:
        return None


def remove_legacy_pages(apps, schema_editor):
    """Get rid of the legacy page rows without breaking the Wagtail tree.

    The Wagtail Site model requires a root page, so a Site whose root is a legacy
    page keeps that very row, turned into a plain wagtailcore.Page (it is simply
    re-typed; no new tree node is invented). Every other legacy page is deleted.
    All settings were already copied by migration 0019.
    """
    Page = apps.get_model("wagtailcore", "Page")
    Site = apps.get_model("wagtailcore", "Site")
    ContentType = apps.get_model("contenttypes", "ContentType")

    legacy_ids = set()
    for name in LEGACY_PAGE_MODELS:
        legacy_ids.update(apps.get_model("home", name).objects.values_list("page_ptr_id", flat=True))
    if not legacy_ids:
        return

    page_ct, _ = ContentType.objects.get_or_create(app_label="wagtailcore", model="page")
    pages = {p.pk: p.path for p in Page.objects.all()}

    # Pages that must survive as plain pages: roots of Sites, and any legacy page that
    # still has a non-legacy page somewhere below it (so nothing is orphaned).
    demote = {s.root_page_id for s in Site.objects.all() if s.root_page_id in legacy_ids}
    for pk, path in pages.items():
        if pk in legacy_ids:
            continue
        demote.update(a for a in legacy_ids if a != pk and path.startswith(pages[a]))
    delete = legacy_ids - demote

    # Rows that point at pages generically (no real foreign key) would be left dangling.
    affected = {str(pk) for pk in legacy_ids}
    for app, name, kwargs in [
        ("wagtailcore", "Revision", {"base_content_type": page_ct, "object_id__in": affected}),
        ("wagtailcore", "WorkflowState", {"base_content_type": page_ct, "object_id__in": affected}),
        ("wagtailcore", "ReferenceIndex", {"base_content_type": page_ct, "object_id__in": affected}),
        ("wagtailcore", "ReferenceIndex", {"to_content_type": page_ct, "to_object_id__in": affected}),
    ]:
        model = _optional_model(apps, app, name)
        if model is None:
            continue
        if name == "Revision":
            Page.objects.filter(pk__in=legacy_ids).update(latest_revision=None, live_revision=None)
        model.objects.filter(**kwargs).delete()
    PageLogEntry = _optional_model(apps, "wagtailcore", "PageLogEntry")
    if PageLogEntry is not None:
        PageLogEntry.objects.filter(page_id__in=legacy_ids).delete()

    Page.objects.filter(pk__in=demote).update(content_type=page_ct, has_unpublished_changes=False)
    # Deleting the parent rows also removes the legacy child rows (and their prayer inlines).
    Page.objects.filter(pk__in=delete).delete()

    # Keep treebeard's child counters consistent after the deletions.
    remaining = list(Page.objects.values_list("pk", "path", "depth", "numchild"))
    counts = {}
    for _pk, path, depth, _n in remaining:
        if depth > 1:
            parent = path[:-4]
            counts[parent] = counts.get(parent, 0) + 1
    for pk, path, _depth, numchild in remaining:
        wanted = counts.get(path, 0)
        if numchild != wanted:
            Page.objects.filter(pk=pk).update(numchild=wanted)


def remove_legacy_content_types(apps, schema_editor):
    ContentType = apps.get_model("contenttypes", "ContentType")
    ContentType.objects.filter(app_label="home", model__in=LEGACY_CONTENT_TYPES).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0022_default_colors'),
        ('contenttypes', '0002_remove_content_type_name'),
        ('wagtailcore', '0094_alter_page_locale'),
    ]

    operations = [
        migrations.RunPython(remove_legacy_pages, migrations.RunPython.noop),
        # The prayer inline points at PrayerTimesPage, so it goes first.
        migrations.DeleteModel(
            name='PrayerSettingsPrayerTimesPage',
        ),
        migrations.DeleteModel(
            name='GeneralPage',
        ),
        migrations.DeleteModel(
            name='PrayerTimesPage',
        ),
        migrations.DeleteModel(
            name='SiteRootPage',
        ),
        migrations.RunPython(remove_legacy_content_types, migrations.RunPython.noop),
    ]
