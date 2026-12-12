# SPDX-License-Identifier: GPL-3.0-or-later

from pathlib import Path

import bpy
from bpy.app.handlers import persistent
from bpy_extras import view3d_utils

from . import library, materials, workspace


_listeners = {}


def _preset_at_selection(context):
    asset = context.asset
    if (asset is None or asset.id_type != 'MATERIAL' or asset.local_id is not None
            or not any(item.full_path == asset.full_path for item in context.selected_assets)):
        return None
    path = Path(asset.full_library_path)
    return next((key for key, _, entry in library._entries() if entry == path), None)


def _contains(region, x, y):
    return region.x <= x < region.x + region.width and region.y <= y < region.y + region.height


def _destination(context, x, y):
    for area in context.screen.areas:
        if area.type != 'VIEW_3D':
            continue
        region = next((item for item in area.regions if item.type == 'WINDOW'), None)
        if region is None or not _contains(region, x, y):
            continue
        if any(item.type in {'TOOLS', 'UI', 'HUD', 'ASSET_SHELF', 'ASSET_SHELF_HEADER'}
               and item.width > 1 and item.height > 1 and _contains(item, x, y)
               for item in area.regions):
            return None
        with context.temp_override(area=area, region=region):
            region_view = bpy.context.region_data
            if region_view is None:
                return None
            point = (x - region.x, y - region.y)
            origin = view3d_utils.region_2d_to_origin_3d(region, region_view, point)
            ray = view3d_utils.region_2d_to_vector_3d(region, region_view, point)
            depsgraph = context.evaluated_depsgraph_get()
            hit, _, _, _, obj, _ = context.scene.ray_cast(depsgraph, origin, ray)
        if hit and materials.can_edit(obj) and obj.visible_get(view_layer=context.view_layer,
                                                                 viewport=area.spaces.active):
            return obj
        return None
    return None


class TEXTURE_STUDIO_OT_drag_preset(bpy.types.Operator):
    bl_idname = "texture_studio.drag_preset"
    bl_label = "Drag Preset as Fill Layer"
    bl_options = {'UNDO', 'INTERNAL'}

    @classmethod
    def poll(cls, context):
        return (context.window is not None and workspace.is_texture_studio(context.workspace)
                and context.area is not None and context.area.ui_type == 'ASSETS'
                and context.region is not None and context.region.type == 'WINDOW')

    def invoke(self, context, event):
        params = context.space_data.params
        folder = library.directory()
        if params is None or not any(entry.name == params.asset_library_reference and not entry.use_remote_url
                                     and Path(entry.path) == folder
                                     for entry in context.preferences.filepaths.asset_libraries):
            return {'PASS_THROUGH'}
        bpy.ops.file.select('INVOKE_DEFAULT', open=False, deselect_all=True)
        self._preset = _preset_at_selection(context)
        if self._preset is None:
            return {'PASS_THROUGH'}
        self._source_area = context.area.as_pointer()
        self._start = (event.mouse_x, event.mouse_y)
        self._dragging = False
        context.window_manager.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def cancel(self, context):
        if not self._dragging:
            return
        if context.window is not None:
            context.window.cursor_modal_restore()
        if context.screen is not None:
            for area in context.screen.areas:
                if area.as_pointer() == self._source_area:
                    area.header_text_set(None)
                    break

    def modal(self, context, event):
        if event.type in {'ESC', 'RIGHTMOUSE', 'WINDOW_DEACTIVATE'}:
            self.cancel(context)
            return {'CANCELLED'}
        if event.type == 'MOUSEMOVE' and not self._dragging:
            dx, dy = event.mouse_x - self._start[0], event.mouse_y - self._start[1]
            self._dragging = max(abs(dx), abs(dy)) >= context.preferences.inputs.drag_threshold_mouse
            if self._dragging:
                if context.area is not None:
                    context.area.header_text_set("Drop over a Texture Studio mesh to add a Fill Layer · Esc cancels")
                context.window.cursor_modal_set('PAINT_BRUSH')
        if event.type != 'LEFTMOUSE' or event.value != 'RELEASE':
            return {'RUNNING_MODAL'}

        self.cancel(context)
        dx = event.mouse_x - self._start[0]
        dy = event.mouse_y - self._start[1]
        if not self._dragging and max(abs(dx), abs(dy)) < context.preferences.inputs.drag_threshold_mouse:
            return {'CANCELLED'}
        obj = _destination(context, event.mouse_x, event.mouse_y)
        if obj is None:
            return {'CANCELLED'}
        try:
            library._apply_to_object(obj, self._preset)
        except (ValueError, RuntimeError, OSError) as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        for area in context.screen.areas:
            area.tag_redraw()
        self.report({'INFO'}, f"Added a Fill Layer to {obj.name}")
        return {'FINISHED'}


class TEXTURE_STUDIO_OT_preset_press_listener(bpy.types.Operator):
    bl_idname = "texture_studio.preset_press_listener"
    bl_label = "Listen for Texture Studio Preset Press"
    bl_options = {'INTERNAL'}

    def execute(self, context):
        self._window = context.window.as_pointer()
        if self._window in _listeners:
            return {'CANCELLED'}
        self._token = object()
        _listeners[self._window] = self._token
        context.window_manager.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        if _listeners.get(self._window) is not self._token:
            return {'CANCELLED'}
        if (event.type != 'LEFTMOUSE' or event.value not in {'PRESS', 'DOUBLE_CLICK'}
                or event.shift or event.ctrl or event.alt or event.oskey
                or not workspace.is_texture_studio(context.workspace)):
            return {'PASS_THROUGH'}
        x, y = event.mouse_x, event.mouse_y
        for area in library._browser_areas(context):
            region = next((item for item in area.regions if item.type == 'WINDOW'), None)
            if region is None or not _contains(region, x, y):
                continue
            with context.temp_override(area=area, region=region):
                result = bpy.ops.texture_studio.drag_preset('INVOKE_DEFAULT')
            if 'RUNNING_MODAL' in result:
                return {'RUNNING_MODAL'}
        return {'PASS_THROUGH'}


def _ensure_listeners():
    windows = {window.as_pointer(): window for wm in bpy.data.window_managers for window in wm.windows}
    for pointer in _listeners.keys() - windows.keys():
        del _listeners[pointer]
    for pointer, window in windows.items():
        if pointer not in _listeners and workspace.is_texture_studio(window.workspace):
            with bpy.context.temp_override(window=window, area=None, region=None):
                bpy.ops.texture_studio.preset_press_listener()
    return .2


@persistent
def _clear_listeners(_dummy):
    _listeners.clear()


def register_listener():
    if bpy.app.background:
        return
    for handlers in (bpy.app.handlers.load_pre, bpy.app.handlers.undo_post, bpy.app.handlers.redo_post):
        if _clear_listeners not in handlers:
            handlers.append(_clear_listeners)
    if not bpy.app.timers.is_registered(_ensure_listeners):
        bpy.app.timers.register(_ensure_listeners, first_interval=0, persistent=True)


def unregister_listener():
    if bpy.app.timers.is_registered(_ensure_listeners):
        bpy.app.timers.unregister(_ensure_listeners)
    for handlers in (bpy.app.handlers.load_pre, bpy.app.handlers.undo_post, bpy.app.handlers.redo_post):
        if _clear_listeners in handlers:
            handlers.remove(_clear_listeners)
    _listeners.clear()
