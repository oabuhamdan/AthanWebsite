from django.forms import BaseInlineFormSet
from wagtail.admin.panels import InlinePanel

DEFAULT_PRAYERS = [
    ("Fajr", "Fajr Athan", "Fajr Iqama"),
    ("Dhuhr", "Dhuhr Athan", "Dhuhr Iqama"),
    ("Asr", "Asr Athan", "Asr Iqama"),
    ("Maghrib", "Maghrib Athan", "Maghrib Iqama"),
    ("Isha", "Isha Athan", "Isha Iqama"),
]


class PrayerItemInlineFormSet(BaseInlineFormSet):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # If this is a new instance (unsaved page), prepopulate
        if not self.instance.pk and not self.forms:
            for name, athan, iqama in DEFAULT_PRAYERS:
                self.forms.append(self._construct_form(
                    len(self.forms),
                    initial={
                        "name": name,
                        "label": name,
                        "athan_label": athan,
                        "iqama_label": iqama,
                    }
                ))


class PrayersInlinePanel(InlinePanel):
    def __init__(self, *args, **kwargs):
        self.allow_delete = kwargs.pop('allow_delete', True)
        super().__init__(*args, **kwargs)

    def clone_kwargs(self):
        kwargs = super().clone_kwargs()
        kwargs['allow_delete'] = self.allow_delete
        return kwargs

    class BoundPanel(InlinePanel.BoundPanel):
        template_name = 'admin/panels/inline_panel.html'

        def get_context_data(self, parent_context=None):
            context = super().get_context_data(parent_context=parent_context)
            context['allow_delete'] = self.panel.allow_delete
            return context
