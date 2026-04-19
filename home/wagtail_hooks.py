from wagtail import hooks
from wagtail.models import Site


@hooks.register('construct_main_menu')
def remove_unwanted_menu_items(request, menu_items):
    menu_items[:] = [
        item for item in menu_items
        if item.name in ['settings', 'explorer']
    ]


@hooks.register('construct_settings_menu')
def construct_settings_menu(request, menu_items):
    menu_items[:] = [
        item for item in menu_items
        if item.name in ['mosque-settings', 'iqama-settings', 'jumaa-settings']
    ]


