from django.db import models
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from wagtail.admin.panels import FieldRowPanel, FieldPanel, InlinePanel
from wagtail.contrib.settings.models import register_setting, BaseSiteSetting


class JumaaItems(models.Model):
    settings = ParentalKey('JumaaSettings', on_delete=models.CASCADE, related_name='jumaa_times')
    label = models.CharField(max_length=20, help_text="For example: First Khutbah")
    time = models.TimeField(help_text="When this Jumu'ah starts.")

    panels = [
        FieldRowPanel([
            FieldPanel('label'),
            FieldPanel('time'),
        ])
    ]


@register_setting
class JumaaSettings(BaseSiteSetting, ClusterableModel):
    panels = [
        InlinePanel('jumaa_times', label="Jumu'ah time", heading="Jumu'ah times (up to 5)", min_num=0, max_num=5),
    ]

    class Meta:
        verbose_name = "Jumu'ah"
        verbose_name_plural = "Jumu'ah"
