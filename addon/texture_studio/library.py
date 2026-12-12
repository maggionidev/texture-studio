# SPDX-License-Identifier: GPL-3.0-or-later

from pathlib import Path
from sys import intern
from tempfile import NamedTemporaryFile
from uuid import uuid4

import bpy

from . import decals, filters, layers, materials, painting, workspace


LIBRARY_NAME = "Texture Studio Presets"
PRESET_KEY = "texture_studio_material_preset"
SCHEMA = 1


def directory(*, create=False):
    return Path(bpy.utils.extension_path_user(__package__, path="presets", create=create))


def _entries():
    for path in sorted(directory().glob("*.blend"), key=lambda entry: entry.name[34:].casefold()):
        key, separator, name = path.stem.partition("--")
        if separator and len(key) == 32 and all(char in "0123456789abcdef" for char in key):
            yield key, name, path


def _choices(_operator, _context):
    return [(intern(key), intern(name), "") for key, name, _ in _entries()]


def selected_preset(context):
    asset = context.asset
    if (asset is None or asset.id_type != 'MATERIAL' or asset.local_id is not None
            or not any(item.full_path == asset.full_path for item in context.selected_assets)):
        return None
    path = Path(asset.full_library_path)
    return next((key for key, _, entry in _entries() if entry == path), None)


def _datablocks():
    return set(bpy.data.materials) | set(bpy.data.node_groups) | set(bpy.data.images) | set(bpy.data.texts)


def _discard_unused(created):
    # Strip the fake user only on the temporary material created or appended here.
    for material in (item for item in created if isinstance(item, bpy.types.Material)):
        material.use_fake_user = False
    while unused := {item for item in created if item.users == 0}:
        bpy.data.batch_remove(ids=unused)
        created -= unused


def _active_fill(material):
    shader, stack, conflict = layers.inspect(material)
    if conflict or stack is None:
        raise ValueError(conflict or "Select a Fill Layer to save.")
    layer = layers.active(material, stack.node_tree)
    if (layer is None or layers.is_group(layer) or filters.kind(layer)
            or painting.image_node(layer) or decals.image_node(layer)):
        raise ValueError("Select a Fill Layer to save.")
    return shader, layer


def _snapshot(source, title):
    shader, _ = _active_fill(source)
    asset = materials.new_managed_material(title)
    target = materials.editable_group(asset)
    for name, *_ in materials.CHANNELS:
        target.inputs[name].default_value = shader.inputs[name].default_value
    copy = layers.copy_to_material(source, asset)
    copy.label = title
    asset[PRESET_KEY] = SCHEMA
    asset.preview_render_type = 'SPHERE'
    asset.asset_mark()
    asset.asset_data.description = "Texture Studio material preset. Use Apply Preset as Fill Layer."
    return asset


def _write(asset, title):
    folder = directory(create=True)
    target = folder / f"{uuid4().hex}--{title}.blend"
    with NamedTemporaryFile(prefix=".preset-", suffix=".tmp", dir=folder, delete=False) as file:
        temp = Path(file.name)
    try:
        bpy.data.libraries.write(str(temp), {asset}, path_remap='RELATIVE_ALL', fake_user=True, compress=True)
        temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)


def _apply(material, key):
    path = next((path for entry, _, path in _entries() if entry == key), None)
    if path is None:
        raise ValueError("The selected preset is no longer available.")
    before = _datablocks()
    try:
        with bpy.data.libraries.load(str(path), assets_only=True) as (source, target):
            if len(source.materials) != 1:
                raise ValueError("This file does not contain one Texture Studio material preset.")
            target.materials = source.materials
        asset = target.materials[0]
        if asset is None or asset.get(PRESET_KEY) != SCHEMA:
            raise ValueError("This Texture Studio preset version is unsupported.")
        _, stack, conflict = layers.inspect(asset)
        if conflict or stack is None:
            raise ValueError(conflict or "The preset has no layer stack.")
        order = layers.ordered(stack.node_tree)
        active = order[-1] if order else None
        if layers.has_merge_originals(active):
            if len(order) < 3 or layers.merged_originals(stack.node_tree, active) != order[:-1]:
                raise ValueError("The merged preset has an invalid original layer range.")
        elif len(order) != 1:
            raise ValueError("The preset must contain one Fill Layer.")
        layers._select(asset, stack.node_tree, active)
        _active_fill(asset)
        layers.copy_to_material(asset, material)
    finally:
        _discard_unused(_datablocks() - before)


def _apply_to_object(obj, key):
    material = obj.active_material
    if not materials.is_managed(material):
        raise ValueError("Use a mesh with a Texture Studio material in its active slot.")
    if material.is_editable:
        _apply(material, key)
        return

    # Older versions could natively link a preset over the managed slot. Recover
    # only when that slot still has one unambiguous, editable original.
    slot = obj.material_slots[obj.active_material_index]
    if (slot.link != 'OBJECT' or material.library is None or material.get(PRESET_KEY) != SCHEMA
            or Path(bpy.path.abspath(material.library.filepath)).parent != directory()):
        raise ValueError("The active Texture Studio material is read-only.")
    candidates = set()
    for name, record in obj.items():
        if name.startswith("texture_studio_slot_") and record.get("index") == slot.slot_index:
            original = record.get("managed")
            if materials.editable_group(original) is not None and materials._slot_key(original) == name:
                candidates.add(original)
    if len(candidates) != 1:
        raise ValueError("Could not identify the original Texture Studio material for this slot.")
    original, = candidates
    _apply(original, key)
    slot.material = original


def _browser_areas(context):
    return [area for area in context.screen.areas
            if area.type == 'FILE_BROWSER' and area.ui_type == 'ASSETS'
            and area.spaces.active.params is not None]


def _open_library(context):
    folder = directory(create=True)
    libraries = context.preferences.filepaths.asset_libraries
    entry = next((item for item in libraries if not item.use_remote_url and Path(item.path) == folder), None)
    if entry is None:
        entry = libraries.new(name=LIBRARY_NAME, directory=str(folder))
    area = min(_browser_areas(context), key=lambda browser: browser.y)
    if area.spaces.active.params.asset_library_reference != entry.name:
        area.spaces.active.params.asset_library_reference = entry.name
    window_id, area_id = context.window.as_pointer(), area.as_pointer()
    library_name = entry.name

    def refresh():
        window = next((item for item in bpy.context.window_manager.windows
                       if item.as_pointer() == window_id), None)
        if window is None:
            return
        with bpy.context.temp_override(window=window):
            browser = next((item for item in _browser_areas(bpy.context)
                            if item.as_pointer() == area_id), None)
            if browser is None or browser.spaces.active.params.asset_library_reference != library_name:
                return
            region = next(item for item in browser.regions if item.type == 'WINDOW')
            with bpy.context.temp_override(area=browser, region=region):
                bpy.ops.asset.library_refresh()
            browser.tag_redraw()

    # Refresh after Blender has finished the save operator and its UI notifications.
    bpy.app.timers.register(refresh, first_interval=.1)


def _refresh_preset_browsers():
    folder = directory()
    names = {entry.name for entry in bpy.context.preferences.filepaths.asset_libraries
             if not entry.use_remote_url and Path(entry.path) == folder}
    for window in bpy.context.window_manager.windows:
        with bpy.context.temp_override(window=window):
            for area in _browser_areas(bpy.context):
                if area.spaces.active.params.asset_library_reference not in names | {'ALL'}:
                    continue
                region = next(item for item in area.regions if item.type == 'WINDOW')
                with bpy.context.temp_override(area=area, region=region):
                    bpy.ops.asset.library_refresh()
                area.tag_redraw()


class TEXTURE_STUDIO_OT_delete_preset(bpy.types.Operator):
    bl_idname = "texture_studio.delete_preset"
    bl_label = "Delete Preset"
    bl_description = "Permanently remove a saved preset from the local Texture Studio library"

    key: bpy.props.StringProperty(options={'HIDDEN', 'SKIP_SAVE'})
    preset: bpy.props.EnumProperty(name="Material Preset", items=_choices, options={'SKIP_SAVE'})

    def draw(self, _context):
        self.layout.prop(self, "preset")
        self.layout.label(text="This permanently deletes the preset file.", icon='ERROR')

    def invoke(self, context, event):
        if self.key:
            name = next((name for key, name, _ in _entries() if key == self.key), None)
            if name is None:
                return {'CANCELLED'}
            return context.window_manager.invoke_confirm(
                self, event, message=f'Permanently delete "{name}" from the preset library?')
        if not _choices(self, context):
            self.report({'WARNING'}, "No saved presets.")
            return {'CANCELLED'}
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, _context):
        path = next((path for key, _, path in _entries() if key == (self.key or self.preset)), None)
        if path is None:
            self.report({'WARNING'}, "The selected preset is no longer available.")
            return {'CANCELLED'}
        if any(Path(bpy.path.abspath(item.filepath)) == path for item in bpy.data.libraries):
            self.report({'WARNING'}, "This preset is linked into the current file.")
            return {'CANCELLED'}
        try:
            path.unlink()
        except OSError as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        if not bpy.app.background and not bpy.app.timers.is_registered(_refresh_preset_browsers):
            bpy.app.timers.register(_refresh_preset_browsers, first_interval=.1)
        return {'FINISHED'}


def draw_preset_context_menu(self, context):
    key = selected_preset(context)
    if key is not None:
        self.layout.separator()
        row = self.layout.row()
        row.operator_context = 'INVOKE_DEFAULT'
        row.operator("texture_studio.delete_preset", icon='TRASH').key = key


def draw_delete_preset(self, _context):
    row = self.layout.row()
    row.operator_context = 'INVOKE_DEFAULT'
    row.operator("texture_studio.delete_preset", icon='TRASH')


class TEXTURE_STUDIO_OT_show_presets(bpy.types.Operator):
    bl_idname = "texture_studio.show_presets"
    bl_label = "Show Local Presets"
    bl_description = "Show the local Texture Studio library in this workspace's Asset Browser"

    @classmethod
    def poll(cls, context):
        return workspace.is_texture_studio(context.workspace) and bool(_browser_areas(context))

    def execute(self, context):
        try:
            _open_library(context)
        except (ValueError, RuntimeError, OSError, TypeError) as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        return {'FINISHED'}


class TEXTURE_STUDIO_OT_save_preset(bpy.types.Operator):
    bl_idname = "texture_studio.save_preset"
    bl_label = "Save Material Preset"
    bl_description = "Save the selected Fill Layer with a sphere preview in the local library"

    title: bpy.props.StringProperty(name="Name", maxlen=48)

    @classmethod
    def poll(cls, context):
        return materials.can_edit(context.object) and materials.is_managed(context.object.active_material)

    def invoke(self, context, event):
        try:
            _, fill = _active_fill(context.object.active_material)
        except ValueError as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        self.title = fill.label
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, context):
        title = self.title.strip()
        if (not title or title.endswith(".") or any(ord(char) < 32 or char in '<>:"/\\|?*' for char in title)
                or len(title.encode("utf-8")) > 120):
            self.report({'WARNING'}, "Enter a name without path characters or a final dot.")
            return {'CANCELLED'}
        before = _datablocks()
        try:
            self._asset = _snapshot(context.object.active_material, title)
        except (ValueError, RuntimeError) as error:
            _discard_unused(_datablocks() - before)
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        self._created = _datablocks() - before
        if bpy.app.background:
            return self._finish(context, title)
        try:
            self._asset.asset_generate_preview()
            self._timer = context.window_manager.event_timer_add(.2, window=context.window)
            context.window_manager.modal_handler_add(self)
        except RuntimeError as error:
            _discard_unused(self._created)
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        if event.type != 'TIMER':
            return {'PASS_THROUGH'}
        if bpy.app.is_job_running('RENDER_PREVIEW'):
            return {'RUNNING_MODAL'}
        context.window_manager.event_timer_remove(self._timer)
        return self._finish(context, self.title.strip())

    def _finish(self, context, title):
        try:
            if not bpy.app.background and (self._asset.preview is None
                                           or not all(self._asset.preview.image_size)):
                raise ValueError("Blender could not generate the material preview. Try saving again.")
            _write(self._asset, title)
        except (ValueError, RuntimeError, OSError) as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        finally:
            _discard_unused(self._created)
        if workspace.is_texture_studio(context.workspace) and _browser_areas(context):
            try:
                _open_library(context)
            except (ValueError, RuntimeError, OSError, TypeError) as error:
                self.report({'WARNING'}, f"Preset saved. Asset Browser: {error}")
                return {'FINISHED'}
        self.report({'INFO'}, f"Saved material preset: {title}")
        return {'FINISHED'}


class TEXTURE_STUDIO_OT_apply_preset(bpy.types.Operator):
    bl_idname = "texture_studio.apply_preset"
    bl_label = "Apply Preset as Fill Layer"
    bl_description = "Add a new editable Fill Layer above the existing stack"
    bl_options = {'REGISTER', 'UNDO'}
    bl_property = "preset"

    preset: bpy.props.EnumProperty(name="Material Preset", items=_choices)

    @classmethod
    def poll(cls, context):
        return materials.can_edit(context.object) and materials.is_managed(context.object.active_material)

    def invoke(self, context, event):
        if not _choices(self, context):
            self.report({'WARNING'}, "Save a material preset first.")
            return {'CANCELLED'}
        context.window_manager.invoke_search_popup(self)
        return {'RUNNING_MODAL'}

    def execute(self, context):
        try:
            _apply_to_object(context.object, self.preset)
        except (ValueError, RuntimeError, OSError) as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        return {'FINISHED'}


OPERATORS = (
    TEXTURE_STUDIO_OT_show_presets,
    TEXTURE_STUDIO_OT_save_preset,
    TEXTURE_STUDIO_OT_apply_preset,
    TEXTURE_STUDIO_OT_delete_preset,
)
