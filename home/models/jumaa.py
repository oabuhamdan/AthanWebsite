from django.db import models
from wagtail.admin.panels import FieldRowPanel, FieldPanel, InlinePanel
from wagtail.contrib.settings.models import register_setting, BaseSiteSetting
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel


class JumaaItems(models.Model):
    settings = ParentalKey('JumaaSettings', on_delete=models.CASCADE, related_name='jumaa_times')
    label = models.CharField(max_length=20)
    time = models.TimeField()

    panels = [
        FieldRowPanel([
            FieldPanel('label'),
            FieldPanel('time'),
        ])
    ]


@register_setting
class JumaaSettings(BaseSiteSetting, ClusterableModel):
    panels = [
        InlinePanel('jumaa_times', label="Jumaa Times", min_num=0, max_num=5),
    ]
