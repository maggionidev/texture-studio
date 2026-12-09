# SPDX-License-Identifier: GPL-3.0-or-later

from importlib import reload

import bpy

from . import layers, operators, ui


def register():
    registered = []
    try:
        for cls in operators.OPERATORS + ui.CLASSES:
            if not cls.is_registered:
                bpy.utils.register_class(cls)
                registered.append(cls)
        if not hasattr(bpy.types.Material, layers.ACTIVE_INDEX):
            setattr(bpy.types.Material, layers.ACTIVE_INDEX, bpy.props.IntProperty(min=0))
    except Exception:
        for cls in reversed(registered):
            bpy.utils.unregister_class(cls)
        raise


def unregister():
    for cls in reversed(operators.OPERATORS + ui.CLASSES):
        if cls.is_registered:
            bpy.utils.unregister_class(cls)
    if hasattr(bpy.types.Material, layers.ACTIVE_INDEX):
        delattr(bpy.types.Material, layers.ACTIVE_INDEX)


def reload_ui():
    """Reload the UI module while preserving the add-on's activation state."""
    was_registered = any(panel.is_registered for panel in ui.PANELS)
    unregister()
    reload(ui)
    if was_registered:
        register()
