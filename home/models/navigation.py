from django.db import models
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from wagtail.admin.panels import FieldPanel, FieldRowPanel, InlinePanel, TabbedInterface, ObjectList
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from colorfield.fields import ColorField


# --- Navbar Link ---

class NavbarLink(models.Model):
    settings = ParentalKey('LayoutSettings', on_delete=models.CASCADE, related_name='navbar_links')
    label = models.CharField(max_length=100)
    url = models.URLField(blank=True)
    page = models.ForeignKey(
        'wagtailcore.Page', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='+'
    )
    open_in_new_tab = models.BooleanField(default=False)

    panels = [
        FieldRowPanel([
            FieldPanel('label'),
            FieldPanel('url'),
        ]),
        FieldRowPanel([
            FieldPanel('page'),
            FieldPanel('open_in_new_tab'),
        ]),
    ]

    def get_url(self):
        if self.page:
            return self.page.url
        return self.url


# --- Footer Link ---

class FooterLink(models.Model):
    settings = ParentalKey('LayoutSettings', on_delete=models.CASCADE, related_name='footer_links')
    label = models.CharField(max_length=100)
    url = models.URLField(blank=True)
    page = models.ForeignKey(
        'wagtailcore.Page', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='+'
    )

    panels = [
        FieldRowPanel([
            FieldPanel('label'),
            FieldPanel('url'),
        ]),
        FieldPanel('page'),
    ]

    def get_url(self):
        if self.page:
            return self.page.url
        return self.url


# --- Sidebar Widget ---

class SidebarWidget(models.Model):
    WIDGET_TYPES = [
        ('link', 'Link'),
        ('text', 'Text Block'),
        ('prayer_times', 'Prayer Times'),
    ]

    settings = ParentalKey('LayoutSettings', on_delete=models.CASCADE, related_name='sidebar_widgets')
    widget_type = models.CharField(max_length=20, choices=WIDGET_TYPES, default='link')
    title = models.CharField(max_length=200, blank=True)
    content = models.TextField(blank=True, help_text="Text content or URL depending on widget type")

    panels = [
        FieldPanel('widget_type'),
        FieldPanel('title'),
        FieldPanel('content'),
    ]


# --- Unified Layout Settings ---

@register_setting
class LayoutSettings(BaseSiteSetting, ClusterableModel):
    POSITION_CHOICES = [
        ('left', 'Left'),
        ('right', 'Right'),
    ]

    # Navbar fields
    show_navbar = models.BooleanField(default=True, help_text="Show the navigation bar on the general page")
    navbar_bg_color = ColorField(default='#1b4332', verbose_name="Navbar Background")
    navbar_text_color = ColorField(default='#ffffff', verbose_name="Navbar Text")

    # Footer fields
    footer_text = models.CharField(
        max_length=500, blank=True, default='',
        help_text="Copyright or footer text"
    )
    footer_bg_color = ColorField(default='#1b4332', verbose_name="Footer Background")
    footer_text_color = ColorField(default='#ffffff', verbose_name="Footer Text")

    # Sidebar fields
    show_sidebar = models.BooleanField(default=False, help_text="Show sidebar on the general page")
    sidebar_position = models.CharField(
        max_length=10, choices=POSITION_CHOICES, default='left'
    )
    sidebar_bg_color = ColorField(default='#f5f7fa', verbose_name="Sidebar Background")
    sidebar_text_color = ColorField(default='#333333', verbose_name="Sidebar Text")

    navbar_panels = [
        FieldPanel('show_navbar'),
        FieldRowPanel([
            FieldPanel('navbar_bg_color'),
            FieldPanel('navbar_text_color'),
        ], heading="Navbar Colors"),
        InlinePanel('navbar_links', label="Navigation Links", min_num=0, max_num=10),
    ]

    footer_panels = [
        FieldPanel('footer_text'),
        FieldRowPanel([
            FieldPanel('footer_bg_color'),
            FieldPanel('footer_text_color'),
        ], heading="Footer Colors"),
        InlinePanel('footer_links', label="Footer Links", min_num=0, max_num=10),
    ]

    sidebar_panels = [
        FieldRowPanel([
            FieldPanel('show_sidebar'),
            FieldPanel('sidebar_position'),
        ]),
        FieldRowPanel([
            FieldPanel('sidebar_bg_color'),
            FieldPanel('sidebar_text_color'),
        ], heading="Sidebar Colors"),
        InlinePanel('sidebar_widgets', label="Sidebar Widgets", min_num=0, max_num=10),
    ]

    edit_handler = TabbedInterface([
        ObjectList(navbar_panels, heading='Navbar'),
        ObjectList(footer_panels, heading='Footer'),
        ObjectList(sidebar_panels, heading='Sidebar'),
    ])
