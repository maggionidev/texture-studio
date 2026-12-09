# SPDX-License-Identifier: GPL-3.0-or-later

from importlib import reload

import bpy

from . import operators, ui


def register():
    registered = []
    try:
        for cls in operators.OPERATORS + ui.PANELS:
            if not cls.is_registered:
                bpy.utils.register_class(cls)
                registered.append(cls)
    except Exception:
        for cls in reversed(registered):
            bpy.utils.unregister_class(cls)
        raise


def unregister():
    for cls in reversed(operators.OPERATORS + ui.PANELS):
        if cls.is_registered:
            bpy.utils.unregister_class(cls)


def reload_ui():
    """Reload the UI module while preserving the add-on's activation state."""
    was_registered = any(panel.is_registered for panel in ui.PANELS)
    unregister()
    reload(ui)
    if was_registered:
        register()
