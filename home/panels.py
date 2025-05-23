from wagtail.admin.panels import InlinePanel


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