from wagtail import hooks
from wagtail.admin.menu import MenuItem
from django.urls import reverse


@hooks.register('construct_main_menu')
def remove_unwanted_menu_items(request, menu_items):
    menu_items[:] = [
        item for item in menu_items
        if item.name in ['settings', 'documents', 'images', 'explorer']
    ]


@hooks.register('construct_settings_menu')
def log_setting_items(request, menu_items):
    menu_items[:] = [
        item for item in menu_items
        if item.name in ['mosque-settings', 'iqama-settings', 'jumaa-settings']
    ]