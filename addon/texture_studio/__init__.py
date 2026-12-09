# SPDX-License-Identifier: GPL-3.0-or-later

from importlib import reload

import bpy

from . import ui


def register():
    registered = []
    try:
        for panel in ui.PANELS:
            if not panel.is_registered:
                bpy.utils.register_class(panel)
                registered.append(panel)
    except Exception:
        for panel in reversed(registered):
            bpy.utils.unregister_class(panel)
        raise


def unregister():
    for panel in reversed(ui.PANELS):
        if panel.is_registered:
            bpy.utils.unregister_class(panel)


def reload_ui():
    """Reload the UI module while preserving the add-on's activation state."""
    was_registered = any(panel.is_registered for panel in ui.PANELS)
    unregister()
    reload(ui)
    if was_registered:
        register()
