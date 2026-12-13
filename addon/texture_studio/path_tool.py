# SPDX-License-Identifier: GPL-3.0-or-later
"""Modal controls for editing a Path Layer on the active mesh."""

from math import cos, pi, sin

import bpy
import gpu
from bpy_extras import view3d_utils
from gpu_extras.batch import batch_for_shader
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import layers, materials, paths


_draw_handles = set()


_SHAPES = (
    ('FREE', "Free Draw / Edit Points", "Draw or edit the path point by point"),
    ('RECTANGLE', "Rectangle", "Drag opposite corners of a closed rectangular stroke"),
    ('TRIANGLE', "Triangle", "Drag to size a closed triangular stroke"),
    ('STAR', "Star", "Drag to size a closed five-point star stroke"),
    ('CIRCLE', "Circle", "Drag to size a closed circular stroke"),
)


def _shape_outline(shape, start, end):
    left, right = sorted((start.x, end.x))
    bottom, top = sorted((start.y, end.y))
    half_width, half_height = (right - left) / 2, (top - bottom) / 2
    if min(half_width, half_height) < 2:
        return ()
    if shape == 'RECTANGLE':
        return ((left, bottom), (right, bottom), (right, top), (left, top))
    center = Vector((left + half_width, bottom + half_height))
    if shape == 'TRIANGLE':
        return ((center.x, top), (left, bottom), (right, bottom))
    count = 10 if shape == 'STAR' else 32
    if shape == 'CIRCLE':
        half_width = half_height = min(half_width, half_height)
    outline = []
    for index in range(count):
        angle = pi / 2 + 2 * pi * index / count
        radius = 0.42 if shape == 'STAR' and index % 2 else 1
        outline.append((center.x + cos(angle) * half_width * radius,
                        center.y + sin(angle) * half_height * radius))
    return outline


def clear_draw_handlers():
    while _draw_handles:
        bpy.types.SpaceView3D.draw_handler_remove(_draw_handles.pop(), 'WINDOW')


def _active(context):
    obj = context.object
    if not materials.can_edit(obj) or not materials.is_managed(obj.active_material):
        return None
    material = obj.active_material
    _, stack, conflict = layers.inspect(material)
    layer = layers.active(material, stack.node_tree) if stack is not None and not conflict else None
    return layer if paths.is_path(layer) and not layers.merge_locked(layer) else None


class TEXTURE_STUDIO_OT_add_path(bpy.types.Operator):
    bl_idname = "texture_studio.add_path"
    bl_label = "Add Path"
    bl_description = "Draw a solid stroke on the active mesh using a color and width"
    bl_options = {'UNDO'}

    filepath: bpy.props.StringProperty(subtype='FILE_PATH', options={'HIDDEN', 'SKIP_SAVE'})

    @classmethod
    def poll(cls, context):
        obj = context.object
        return materials.can_edit(obj) and materials.is_managed(obj.active_material)

    def execute(self, context):
        if self.filepath:
            return bpy.ops.texture_studio.add_textured_path(filepath=self.filepath)
        obj = context.object
        try:
            layer = layers.edit(obj.active_material, 'ADD_PATH')
            layer.inputs["Width"].default_value = paths.default_width(obj)
            layer.inputs["Base Color"].default_value = (0.8, 0.12, 0.025, 1.0)
        except (RuntimeError, ValueError) as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        return {'FINISHED'}

    def invoke(self, context, event):
        result = self.execute(context)
        if result == {'FINISHED'} and bpy.ops.texture_studio.edit_path.poll():
            bpy.ops.texture_studio.edit_path('INVOKE_DEFAULT', shape='FREE')
        return result


class TEXTURE_STUDIO_OT_edit_path(bpy.types.Operator):
    bl_idname = "texture_studio.edit_path"
    bl_label = "Edit Path"
    bl_description = "Draw a free path or place a preset on the active mesh"
    bl_options = {'UNDO'}

    shape: bpy.props.EnumProperty(name="Shape", items=_SHAPES, default='FREE', options={'SKIP_SAVE'})

    @classmethod
    def poll(cls, context):
        return (not _draw_handles and _active(context) is not None and context.screen is not None
                and any(area.type == 'VIEW_3D' for area in context.screen.areas))

    def invoke(self, context, event):
        self._area = (context.area if context.area and context.area.type == 'VIEW_3D' else
                      max((area for area in context.screen.areas if area.type == 'VIEW_3D'),
                          key=lambda area: area.width * area.height))
        self._region = next(region for region in self._area.regions if region.type == 'WINDOW')
        self._view = self._area.spaces.active.region_3d
        self._workspace = context.workspace
        self._object = context.object
        self._layer = _active(context)
        self._selected = None
        self._shape_origin = None
        self._placing_shape = self.shape != 'FREE'
        self._dragging = False
        self._stroke_drag = None
        self._preview_batch = None
        self._preview_width = None
        try:
            paths.validate(self._layer)
            self._points = paths.points(self._layer)
            self._original_points = paths.points(self._layer)
            self._surface = BVHTree.FromObject(self._object, context.evaluated_depsgraph_get())
            self._samples = paths.sample(self._points, self._surface)
        except (RuntimeError, ValueError) as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        self._handles = (
            bpy.types.SpaceView3D.draw_handler_add(self._draw_surface, (), 'WINDOW', 'POST_VIEW'),
            bpy.types.SpaceView3D.draw_handler_add(self._draw, (), 'WINDOW', 'POST_PIXEL'),
        )
        _draw_handles.update(self._handles)
        self._set_status()
        context.window_manager.modal_handler_add(self)
        self._area.tag_redraw()
        return {'RUNNING_MODAL'}

    def _set_status(self):
        if self._placing_shape:
            self._workspace.status_text_set(
                "Path · Drag to place a shape on the mesh · Esc to cancel"
            )
            return
        self._workspace.status_text_set(
            "Path · Click to add · Drag point · Alt-drag stroke · Shift-click to insert · C to curve · Delete point · Enter to apply · Esc to cancel"
        )

    def _screen_point(self, point):
        return view3d_utils.location_3d_to_region_2d(
            self._region, self._view, self._object.matrix_world @ Vector(point[:3]),
        )

    def _draw_surface(self):
        if bpy.context.region != self._region or len(self._samples) < 2:
            return
        width = self._layer.inputs["Width"].default_value
        shader = gpu.shader.from_builtin('UNIFORM_COLOR')
        if self._preview_batch is None or self._preview_width != width:
            triangles = paths.preview_triangles(self._samples, self._surface, width)
            self._preview_batch = batch_for_shader(shader, 'TRIS', {"pos": triangles})
            self._preview_width = width
        color = self._layer.inputs["Base Color"].default_value[:3]
        if paths.image_node(self._layer) is not None:
            color = (0.15, 0.64, 0.95)
        depth = gpu.state.depth_test_get()
        blend = gpu.state.blend_get()
        try:
            gpu.state.depth_test_set('LESS_EQUAL')
            gpu.state.blend_set('ALPHA')
            with gpu.matrix.push_pop():
                gpu.matrix.multiply_matrix(self._object.matrix_world)
                shader.bind()
                shader.uniform_float("color", (*color, 0.82))
                self._preview_batch.draw(shader)
        finally:
            gpu.state.blend_set(blend)
            gpu.state.depth_test_set(depth)

    def _draw(self):
        if bpy.context.region != self._region or not self._points:
            return
        shader = gpu.shader.from_builtin('UNIFORM_COLOR')
        samples = [self._screen_point(position) for position, _ in self._samples]
        lines = [point for a, b in zip(samples, samples[1:]) if a is not None and b is not None
                 for point in (a, b)]
        shader.bind()
        if lines:
            shader.uniform_float("color", (0.1, 0.76, 1.0, 1))
            batch_for_shader(shader, 'LINES', {"pos": lines}).draw(shader)
        try:
            gpu.state.point_size_set(11.0)
            for index, point in enumerate(self._points):
                position = self._screen_point(point)
                if position is not None:
                    color = (1, 0.58, 0.15, 1) if index == self._selected else (0.84, 0.96, 1, 1)
                    shader.uniform_float("color", color)
                    batch_for_shader(shader, 'POINTS', {"pos": [position]}).draw(shader)
        finally:
            gpu.state.point_size_set(1.0)

    def _hit(self, mouse):
        origin = view3d_utils.region_2d_to_origin_3d(self._region, self._view, mouse)
        direction = view3d_utils.region_2d_to_vector_3d(self._region, self._view, mouse)
        inverse = self._object.matrix_world.inverted_safe()
        location, normal, _, _ = self._surface.ray_cast(
            inverse @ origin, (inverse.to_3x3() @ direction).normalized(),
        )
        return [*location, *normal, False] if location is not None else None

    def _nearest_point(self, mouse, ui_scale):
        closest = (20 * ui_scale, None)
        for index, point in enumerate(self._points):
            position = self._screen_point(point)
            if position is not None and (distance := (mouse - position).length) < closest[0]:
                closest = (distance, index)
        return closest[1]

    def _insertion_index(self, mouse):
        closest = (float('inf'), len(self._points))
        screen = [self._screen_point(point) for point in self._points]
        for index, (start, end) in enumerate(zip(screen, screen[1:]), start=1):
            if start is None or end is None:
                continue
            delta = end - start
            length_squared = delta.length_squared
            fraction = min(1.0, max(0.0, (mouse - start).dot(delta) / length_squared)) if length_squared else 0
            distance = (mouse - (start + fraction * delta)).length_squared
            if distance < closest[0]:
                closest = (distance, index)
        return closest[1]

    def _refresh(self):
        self._samples = paths.sample(self._points, self._surface)
        self._preview_batch = None
        self._area.tag_redraw()

    def _commit(self):
        original = self._layer.node_tree
        working = original.copy()
        try:
            layers._rebind_fill(self._layer, working)
            paths.update(self._layer, self._points, self._samples)
        except Exception:
            if self._layer.node_tree == working:
                layers._rebind_fill(self._layer, original)
            paths.discard(working)
            raise
        paths.discard(original)

    def _finish(self):
        for handle in self._handles:
            if handle in _draw_handles:
                _draw_handles.remove(handle)
                bpy.types.SpaceView3D.draw_handler_remove(handle, 'WINDOW')
        self._workspace.status_text_set(None)
        try:
            self._area.tag_redraw()
        except ReferenceError:
            pass

    def cancel(self, context):
        self._finish()

    def modal(self, context, event):
        if context.workspace != self._workspace or context.object != self._object or _active(context) != self._layer:
            self._finish()
            return {'CANCELLED'}
        if event.type == 'ESC' and event.value == 'PRESS':
            self._finish()
            return {'CANCELLED'}
        if event.type in {'RET', 'NUMPAD_ENTER'} and event.value == 'PRESS':
            if self._placing_shape:
                return {'RUNNING_MODAL'}
            changed = self._points != self._original_points or len(self._points) > 1
            if changed:
                try:
                    self._commit()
                except (RuntimeError, ValueError) as error:
                    self.report({'WARNING'}, str(error))
                    self._finish()
                    return {'CANCELLED'}
            self._finish()
            return {'FINISHED'} if changed else {'CANCELLED'}

        x, y = event.mouse_x, event.mouse_y
        mouse = Vector((x - self._region.x, y - self._region.y))
        inside = (0 <= mouse.x < self._region.width and 0 <= mouse.y < self._region.height
                  and not any(region.type in {'UI', 'TOOLS'} and region.width > 1
                              and region.x <= x < region.x + region.width
                              and region.y <= y < region.y + region.height for region in self._area.regions))
        if event.type == 'LEFTMOUSE' and event.value == 'RELEASE' and (self._dragging or self._stroke_drag):
            self._dragging = False
            self._stroke_drag = None
            return {'RUNNING_MODAL'}
        if not inside:
            if self._shape_origin is not None and event.type == 'LEFTMOUSE' and event.value == 'RELEASE':
                self._shape_origin = None
                self._points = self._original_points
                self._refresh()
                return {'RUNNING_MODAL'}
            return {'PASS_THROUGH'}
        try:
            if self._placing_shape:
                return self._place_shape(event, mouse)
            return self._edit(context, event, mouse)
        except (RuntimeError, ValueError) as error:
            self.report({'WARNING'}, str(error))
            self._finish()
            return {'CANCELLED'}

    def _place_shape(self, event, mouse):
        if event.ctrl and event.type == 'Z':
            return {'RUNNING_MODAL'}
        if event.type == 'LEFTMOUSE' and event.value == 'PRESS':
            if self._hit(mouse) is not None:
                self._shape_origin = mouse
            return {'RUNNING_MODAL'}
        if self._shape_origin is None or event.type not in {'MOUSEMOVE', 'LEFTMOUSE'}:
            return {'PASS_THROUGH'}
        outline = _shape_outline(self.shape, self._shape_origin, mouse)
        projected = [self._hit(point) for point in outline]
        valid = bool(projected) and all(point is not None for point in projected)
        points = [*projected, projected[0].copy()] if valid else self._original_points
        if points != self._points:
            self._points = points
            self._refresh()
        if event.type == 'LEFTMOUSE' and event.value == 'RELEASE':
            self._shape_origin = None
            if valid:
                self._placing_shape = False
                self._set_status()
            else:
                self.report({'WARNING'}, "Drag a shape whose outline fits on the active mesh.")
        return {'RUNNING_MODAL'}

    def _edit(self, context, event, mouse):
        if event.type == 'LEFTMOUSE' and event.value == 'PRESS':
            if event.alt and self._points:
                screen = [self._screen_point(point) for point in self._points]
                if all(position is not None for position in screen):
                    self._stroke_drag = (mouse, screen)
                return {'RUNNING_MODAL'}
            self._selected = self._nearest_point(mouse, context.preferences.system.ui_scale)
            if self._selected is not None and not event.shift:
                self._dragging = True
                self._drag_offset = self._screen_point(self._points[self._selected]) - mouse
                self._area.tag_redraw()
                return {'RUNNING_MODAL'}
            if (point := self._hit(mouse)) is not None:
                if len(self._points) >= paths.MAX_POINTS:
                    self.report({'WARNING'}, f"A path supports up to {paths.MAX_POINTS} control points.")
                    return {'RUNNING_MODAL'}
                index = self._insertion_index(mouse) if event.shift else len(self._points)
                if 0 < index < len(self._points):
                    point[6] = self._points[index - 1][6]
                self._points.insert(index, point)
                self._selected = index
                self._dragging = True
                self._drag_offset = Vector((0, 0))
                self._refresh()
            return {'RUNNING_MODAL'}
        if event.type == 'MOUSEMOVE' and self._stroke_drag:
            origin, screen = self._stroke_drag
            delta = mouse - origin
            moved = [self._hit(position + delta) for position in screen]
            if all(point is not None for point in moved):
                for point, previous in zip(moved, self._points, strict=True):
                    point[6] = previous[6]
                self._points = moved
                self._refresh()
            return {'RUNNING_MODAL'}
        if event.type == 'MOUSEMOVE' and self._dragging:
            if (point := self._hit(mouse + self._drag_offset)) is not None:
                point[6] = self._points[self._selected][6]
                if (len(self._points) > 2 and self._points[0][:3] == self._points[-1][:3]
                        and self._selected in (0, len(self._points) - 1)):
                    other_end = -1 if self._selected == 0 else 0
                    self._points[other_end][:6] = point[:6]
                self._points[self._selected] = point
                self._refresh()
            return {'RUNNING_MODAL'}
        if event.value == 'PRESS' and event.type in {'DEL', 'X', 'C'}:
            index = self._nearest_point(mouse, context.preferences.system.ui_scale)
            if index is None:
                index = self._selected
            if index is not None:
                if event.type == 'C':
                    index = min(index, len(self._points) - 2)
                    if index < 0:
                        return {'RUNNING_MODAL'}
                    self._points[index][6] = not self._points[index][6]
                else:
                    self._points.pop(index)
                    self._selected = None
                self._refresh()
            return {'RUNNING_MODAL'}
        if event.ctrl and event.type == 'Z':
            return {'RUNNING_MODAL'}
        return {'PASS_THROUGH'}
