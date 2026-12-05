from django.db import models
from wagtail import blocks
from wagtail.admin.panels import FieldPanel
from wagtail.fields import StreamField
from wagtail.images.blocks import ImageChooserBlock
from wagtail.embeds.blocks import EmbedBlock
from wagtail.models import Page
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting


# --- StreamField Block Definitions ---

class BannerBlock(blocks.StructBlock):
    heading = blocks.CharBlock(required=True, max_length=200)
    subheading = blocks.CharBlock(required=False, max_length=300)
    image = ImageChooserBlock(required=False)
    button_text = blocks.CharBlock(required=False, max_length=50)
    button_url = blocks.URLBlock(required=False)

    class Meta:
        template = 'blocks/banner_block.html'
        icon = 'image'
        label = 'Banner'


class AnnouncementBlock(blocks.StructBlock):
    title = blocks.CharBlock(required=True, max_length=200)
    body = blocks.RichTextBlock(required=True)
    date = blocks.DateBlock(required=False)
    urgency = blocks.ChoiceBlock(choices=[
        ('normal', 'Normal'),
        ('important', 'Important'),
        ('urgent', 'Urgent'),
    ], default='normal')

    class Meta:
        template = 'blocks/announcement_block.html'
        icon = 'warning'
        label = 'Announcement'


class CallToActionBlock(blocks.StructBlock):
    heading = blocks.CharBlock(required=True, max_length=200)
    description = blocks.TextBlock(required=False)
    button_text = blocks.CharBlock(required=True, max_length=50)
    button_url = blocks.URLBlock(required=True)

    class Meta:
        template = 'blocks/cta_block.html'
        icon = 'link-external'
        label = 'Call to Action'


class PrayerWidgetBlock(blocks.StructBlock):
    heading = blocks.CharBlock(required=False, default='Prayer Times', max_length=100)

    class Meta:
        template = 'blocks/prayer_widget_block.html'
        icon = 'time'
        label = 'Prayer Times Widget'


class SpacerBlock(blocks.StructBlock):
    height = blocks.ChoiceBlock(choices=[
        ('small', 'Small (20px)'),
        ('medium', 'Medium (40px)'),
        ('large', 'Large (80px)'),
    ], default='medium')

    class Meta:
        template = 'blocks/spacer_block.html'
        icon = 'arrows-up-down'
        label = 'Spacer'


class CardBlock(blocks.StructBlock):
    title = blocks.CharBlock(required=True, max_length=200)
    body = blocks.RichTextBlock(required=False)
    image = ImageChooserBlock(required=False)
    link_url = blocks.URLBlock(required=False)

    class Meta:
        template = 'blocks/card_block.html'
        icon = 'doc-full'
        label = 'Card'


class GalleryBlock(blocks.StructBlock):
    heading = blocks.CharBlock(required=False, max_length=200)
    images = blocks.ListBlock(ImageChooserBlock())

    class Meta:
        template = 'blocks/gallery_block.html'
        icon = 'image'
        label = 'Image Gallery'


# --- GeneralPage Model ---

class GeneralPage(Page):
    template = 'home_page.html'
    parent_page_types = ['home.SiteRootPage', 'home.GeneralPage']
    subpage_types = ['home.PrayerTimesPage', 'home.GeneralPage']

    body = StreamField([
        ('rich_text', blocks.RichTextBlock(icon='pilcrow', label='Rich Text')),
        ('image', ImageChooserBlock()),
        ('banner', BannerBlock()),
        ('announcement', AnnouncementBlock()),
        ('gallery', GalleryBlock()),
        ('video_embed', EmbedBlock(icon='media', label='Video Embed')),
        ('call_to_action', CallToActionBlock()),
        ('card_row', blocks.ListBlock(CardBlock(), icon='list-ul', label='Card Row')),
        ('spacer', SpacerBlock()),
        ('prayer_widget', PrayerWidgetBlock()),
        ('raw_html', blocks.RawHTMLBlock(icon='code', label='Raw HTML')),
    ], use_json_field=True, blank=True)

    content_panels = Page.content_panels + [
        FieldPanel('body'),
    ]


@register_setting(icon="home")
class HomeSettings(BaseSiteSetting):
    """Content of the public home page ('/')."""

    body = StreamField([
        ('rich_text', blocks.RichTextBlock(icon='pilcrow', label='Rich Text')),
        ('image', ImageChooserBlock()),
        ('banner', BannerBlock()),
        ('announcement', AnnouncementBlock()),
        ('gallery', GalleryBlock()),
        ('video_embed', EmbedBlock(icon='media', label='Video Embed')),
        ('call_to_action', CallToActionBlock()),
        ('card_row', blocks.ListBlock(CardBlock(), icon='list-ul', label='Card Row')),
        ('spacer', SpacerBlock()),
        ('prayer_widget', PrayerWidgetBlock()),
        ('raw_html', blocks.RawHTMLBlock(icon='code', label='Raw HTML')),
    ], use_json_field=True, blank=True, verbose_name="Page content",
        help_text="Build the home page by adding blocks: announcements, banners, text, images, the prayer times widget...")

    panels = [FieldPanel('body')]

    class Meta:
        verbose_name = "Home Page"
        verbose_name_plural = "Home Page"

    @property
    def title(self):
        return "Home"
