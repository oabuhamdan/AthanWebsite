from wagtail import hooks

from home.admin_setup import MosqueSetupPanel

# The site is driven by settings, not a page tree: hide the Pages explorer.
MAIN_MENU = ['settings', 'images']
MAIN_MENU_LABEL = 'Mosque Setup'

# Menu item name (slug of the model's verbose_name) -> (plain-language label, order)
SETTINGS_MENU = {
    'mosque-location': ('Mosque & Location', 100),
    'prayer-times-iqama': ('Prayer Times & Iqama', 200),
    'jumuah': ("Jumu'ah", 300),
    'screen-display': ('Screen Display', 400),
    'home-page': ('Home Page', 500),
    'website-layout': ('Website Layout', 600),
}


@hooks.register('construct_homepage_panels')
def mosque_setup_panels(request, panels):
    panels[:] = [MosqueSetupPanel(request)]


@hooks.register('construct_main_menu')
def remove_unwanted_menu_items(request, menu_items):
    menu_items[:] = [item for item in menu_items if item.name in MAIN_MENU]
    for item in menu_items:
        if item.name == 'settings':
            item.label = MAIN_MENU_LABEL
            item.order = 100
    menu_items.sort(key=lambda item: item.order)


@hooks.register('construct_settings_menu')
def construct_settings_menu(request, menu_items):
    menu_items[:] = [item for item in menu_items if item.name in SETTINGS_MENU]
    for item in menu_items:
        item.label, item.order = SETTINGS_MENU[item.name]
    menu_items.sort(key=lambda item: item.order)
