# SPDX-License-Identifier: GPL-3.0-or-later

import bpy
from bpy_extras import view3d_utils
import numpy as np

from . import bucket, layers, painting


class TEXTURE_STUDIO_OT_bucket_fill(bpy.types.Operator):
    bl_idname = "texture_studio.bucket_fill"
    bl_label = "Bucket Fill"
    bl_description = "Fill the active paint image by viewport geometry or face selection"
    bl_options = {'UNDO'}

    target: bpy.props.EnumProperty(
        items=(('COLOR', "Layer Image", ""), ('A', "Mask A", ""), ('B', "Mask B", "")),
        options={'HIDDEN', 'SKIP_SAVE'},
    )
    mode: bpy.props.EnumProperty(name="Region", items=bucket.MODES)
    action: bpy.props.EnumProperty(name="Action", items=(
        ('ADD', "Add", "Replace the region with the fill color or mask value"),
        ('REMOVE', "Remove", "Clear the region to reveal what's underneath"),
    ))
    color: bpy.props.FloatVectorProperty(
        name="Color", subtype='COLOR', size=3, min=0, max=1, default=(1, 1, 1),
    )
    value: bpy.props.FloatProperty(name="Mask Value", min=0, max=1, default=1)
    margin: bpy.props.IntProperty(name="Margin (px)", min=0, max=16, default=2)
    face_index: bpy.props.IntProperty(default=-1, options={'HIDDEN', 'SKIP_SAVE'})

    @classmethod
    def poll(cls, context):
        obj = context.object
        return obj is not None and obj.type == 'MESH' and obj.mode == 'OBJECT' and obj.is_editable

    def invoke(self, context, _event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "mode")
        layout.prop(self, "action", expand=True)
        if self.action == 'ADD':
            layout.prop(self, "color" if self.target == 'COLOR' else "value")
        if self.mode != 'FULL':
            layout.prop(self, "margin")
        if self.mode in bucket.CLICK_MODES:
            layout.label(text="Click a face in the 3D Viewport.")
        elif self.mode == 'SELECTION':
            layout.label(text="Uses faces selected in Edit Mode.")

    def _target(self, obj):
        material = obj.active_material
        _, stack, conflict = layers.inspect(material)
        layer = layers.active(material, stack.node_tree) if stack is not None and not conflict else None
        texture = layers.paint_target(layer, self.target)
        if texture is None:
            raise ValueError(conflict or "Select a Paint Layer or Paint Mask.")
        uv = obj.data.uv_layers.get(painting.uv_name(texture))
        if uv is None:
            raise ValueError("The paint target's UV map is missing.")
        if painting.channel(layer) == "Normal" and self.target == 'COLOR' and not uv.active_render:
            raise ValueError("Set the Normal Paint Layer's UV map as the render UV.")
        return texture, uv

    def _apply(self, context, seed=None):
        obj = context.object
        texture, uv = self._target(obj)
        image = texture.image
        size = tuple(image.size)
        if self.mode == 'FULL':
            covered = np.ones((size[1], size[0]), dtype=np.bool_)
            overlap = shared = 0
        else:
            eligible = {face.index for face in obj.data.polygons
                        if face.material_index == obj.active_material_index}
            visible = {index for index in eligible if not obj.data.polygons[index].hide}
            selected = bucket.faces_for(obj.data, uv, visible, self.mode, seed)
            if not selected:
                raise ValueError("Select faces of the active material in Edit Mode.")
            covered, overlap, shared = bucket.coverage(
                obj.data, uv, eligible, selected, size, self.margin,
            )
        if not covered.any():
            if shared:
                raise ValueError("Overlapping UVs. No exclusive target pixels could be filled.")
            raise ValueError("The selected faces cover no pixels in UV tile 0–1.")
        rgb = self.color if self.target == 'COLOR' else (self.value,) * 3
        pixels = bucket.color_pixels(image, covered, rgb, self.action == 'REMOVE')
        if pixels is None:
            self.report({'WARNING'} if overlap else {'INFO'},
                        "Overlapping UVs. No pixels changed." if overlap else "No pixels changed.")
            return {'CANCELLED'}
        # Object-mode undo records the material's image pointer and packed datablocks.
        checkpoint = image.is_dirty or not image.packed_file
        painting.pack(image)
        if checkpoint and not bpy.app.background and context.preferences.edit.use_global_undo:
            bpy.ops.ed.undo_push(message="Before Bucket Fill")
        replacement = image.copy()
        try:
            replacement.pixels.foreach_set(pixels)
            replacement.update()
            painting.pack(replacement)
        except Exception:
            bpy.data.images.remove(replacement)
            raise
        name = image.name
        texture.image = replacement
        for area in context.screen.areas if context.screen else ():
            if area.type == 'IMAGE_EDITOR' and area.spaces.active.image == image:
                area.spaces.active.image = replacement
        if image.users == 0:
            bpy.data.images.remove(image)
            replacement.name = name

        message = f"{'Cleared' if self.action == 'REMOVE' else 'Filled'} {int(covered.sum()):,} pixels."
        if overlap:
            message += f" Overlapping UVs. {shared:,} shared pixels protected."
        self.report({'WARNING'} if overlap else {'INFO'}, message)
        return {'FINISHED'}

    def execute(self, context):
        try:
            if self.mode not in bucket.CLICK_MODES or self.face_index >= 0:
                return self._apply(context, self.face_index)
            texture, _ = self._target(context.object)
            if context.screen is None:
                raise ValueError("Open a 3D Viewport to pick faces.")
            self._area = (context.area if context.area and context.area.type == 'VIEW_3D'
                          else next((area for area in context.screen.areas if area.type == 'VIEW_3D'), None))
            if self._area is None:
                raise ValueError("Open a 3D Viewport to pick faces.")
            self._region = next(region for region in self._area.regions if region.type == 'WINDOW')
            self._object = context.object
            self._image = texture.image
            self._workspace = context.workspace
            self._workspace.status_text_set("Bucket Fill · Left click a face · Esc to cancel")
            context.window.cursor_modal_set('CROSSHAIR')
            context.window_manager.modal_handler_add(self)
            return {'RUNNING_MODAL'}
        except (ValueError, RuntimeError) as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}

    def cancel(self, context):
        context.window.cursor_modal_restore()
        self._workspace.status_text_set(None)

    def modal(self, context, event):
        if event.type in {'ESC', 'RIGHTMOUSE'} and event.value == 'PRESS':
            self.cancel(context)
            return {'CANCELLED'}
        if (context.workspace != self._workspace or context.object != self._object
                or context.object.mode != 'OBJECT' or self._area not in context.screen.areas[:]
                or self._area.type != 'VIEW_3D'):
            self.cancel(context)
            return {'CANCELLED'}
        if event.type != 'LEFTMOUSE' or event.value != 'PRESS':
            return {'PASS_THROUGH'}
        x, y = event.mouse_x - self._region.x, event.mouse_y - self._region.y
        if not (0 <= x < self._region.width and 0 <= y < self._region.height):
            return {'PASS_THROUGH'}
        if any(region.type in {'UI', 'TOOLS'} and region.width > 1 and region.height > 1
               and region.x <= event.mouse_x < region.x + region.width
               and region.y <= event.mouse_y < region.y + region.height
               for region in self._area.regions):
            return {'PASS_THROUGH'}
        try:
            if self._target(context.object)[0].image != self._image:
                raise ValueError("The paint target changed. Start Bucket Fill again.")
            view = self._area.spaces.active.region_3d
            origin = view3d_utils.region_2d_to_origin_3d(self._region, view, (x, y))
            direction = view3d_utils.region_2d_to_vector_3d(self._region, view, (x, y))
            hit, _, _, face, obj, _ = context.scene.ray_cast(context.evaluated_depsgraph_get(), origin, direction)
            if not hit or obj != context.object or face < 0:
                raise ValueError("Click a visible face of the active mesh with a valid original face.")
            return self._apply(context, face)
        except (ValueError, RuntimeError) as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        finally:
            self.cancel(context)
