# SPDX-License-Identifier: GPL-3.0-or-later

from importlib import reload

import bpy

from . import bucket_tool, layers, operators, painting, preset_drag, preview_pause, ui


def _active_layer_changed(material, context):
    obj = getattr(context, "object", None)
    if obj is None or obj.active_material != material:
        return
    editors = tuple(painting.paint_editors(context.screen))
    if obj.mode == 'TEXTURE_PAINT' or editors:
        _, stack, conflict = layers.inspect(material)
        layer = layers.active(material, stack.node_tree) if stack is not None and not conflict else None
        painting.selection_changed(material, context, stack, layers.paint_targets(layer), editors)


def register():
    registered = []
    try:
        for cls in operators.OPERATORS + ui.CLASSES:
            if not cls.is_registered:
                bpy.utils.register_class(cls)
                registered.append(cls)
        if not hasattr(bpy.types.Material, layers.ACTIVE_INDEX):
            setattr(bpy.types.Material, layers.ACTIVE_INDEX,
                    bpy.props.IntProperty(min=0, update=_active_layer_changed))
        if painting.pack_on_save not in bpy.app.handlers.save_pre:
            bpy.app.handlers.save_pre.append(painting.pack_on_save)
        bucket_tool.register_history()
        preset_drag.register_listener()
        menu = getattr(bpy.types, "UI_MT_button_context_menu", None)
        if menu is not None:
            menu.remove(ui.draw_layer_context_menu)
            menu.append(ui.draw_layer_context_menu)
        preview_pause.register()
    except Exception:
        for cls in reversed(registered):
            bpy.utils.unregister_class(cls)
        raise


def unregister():
    preview_pause.unregister()
    menu = getattr(bpy.types, "UI_MT_button_context_menu", None)
    if menu is not None:
        menu.remove(ui.draw_layer_context_menu)
    preset_drag.unregister_listener()
    bucket_tool.unregister_history()
    if painting.pack_on_save in bpy.app.handlers.save_pre:
        bpy.app.handlers.save_pre.remove(painting.pack_on_save)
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
