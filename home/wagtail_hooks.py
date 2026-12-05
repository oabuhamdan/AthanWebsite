from wagtail import hooks

# The site is driven by settings, not a page tree: hide the Pages explorer.
MAIN_MENU = ['settings', 'images']
SETTINGS_MENU = [
    'mosque-settings', 'iqama-settings', 'jumaa-settings',
    'prayer-times-screen', 'home-page', 'layout-settings',
]


@hooks.register('construct_main_menu')
def remove_unwanted_menu_items(request, menu_items):
    menu_items[:] = [item for item in menu_items if item.name in MAIN_MENU]


@hooks.register('construct_settings_menu')
def construct_settings_menu(request, menu_items):
    menu_items[:] = [item for item in menu_items if item.name in SETTINGS_MENU]
