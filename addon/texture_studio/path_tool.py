# SPDX-License-Identifier: GPL-3.0-or-later
"""Modal controls for editing a Path Layer on the active mesh."""

import bpy
import gpu
from bpy_extras import view3d_utils
from gpu_extras.batch import batch_for_shader
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import layers, materials, paths


_draw_handles = set()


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


class TEXTURE_STUDIO_OT_edit_path(bpy.types.Operator):
    bl_idname = "texture_studio.edit_path"
    bl_label = "Edit Path"
    bl_description = "Place, drag, insert, and remove stroke points on the active mesh"
    bl_options = {'UNDO'}

    @classmethod
    def poll(cls, context):
        return (_active(context) is not None and context.screen is not None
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
        self._original = self._layer.node_tree
        self._working = None
        self._selected = None
        self._dragging = False
        try:
            paths.validate(self._layer)
            self._points = paths.points(self._layer)
            self._surface = BVHTree.FromObject(self._object, context.evaluated_depsgraph_get())
            self._samples = paths.sample(self._points, self._surface)
        except (RuntimeError, ValueError) as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        self._draw_handle = bpy.types.SpaceView3D.draw_handler_add(self._draw, (), 'WINDOW', 'POST_PIXEL')
        _draw_handles.add(self._draw_handle)
        self._workspace.status_text_set(
            "Path · Click to add · Drag to move · Shift-click to insert · C to curve · Delete to remove · Enter to finish · Esc to cancel"
        )
        context.window_manager.modal_handler_add(self)
        self._area.tag_redraw()
        return {'RUNNING_MODAL'}

    def _screen_point(self, point):
        return view3d_utils.location_3d_to_region_2d(
            self._region, self._view, self._object.matrix_world @ Vector(point[:3]),
        )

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
            gpu.state.point_size_set(8.0)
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
        closest = (14 * ui_scale, None)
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
        if self._working is None:
            self._working = self._original.copy()
            layers._rebind_fill(self._layer, self._working)
        paths.update(self._layer, self._points, self._samples)
        self._area.tag_redraw()

    def _finish(self, *, restore=False):
        if self._draw_handle in _draw_handles:
            _draw_handles.remove(self._draw_handle)
            bpy.types.SpaceView3D.draw_handler_remove(self._draw_handle, 'WINDOW')
        self._workspace.status_text_set(None)
        try:
            if self._working is not None:
                if restore and self._layer.node_tree == self._working:
                    layers._rebind_fill(self._layer, self._original)
                paths.discard(self._working if restore else self._original)
            self._area.tag_redraw()
        except ReferenceError:
            pass

    def cancel(self, context):
        self._finish(restore=True)

    def modal(self, context, event):
        if context.workspace != self._workspace or context.object != self._object or _active(context) != self._layer:
            self._finish(restore=True)
            return {'CANCELLED'}
        if event.type == 'ESC' and event.value == 'PRESS':
            self._finish(restore=True)
            return {'CANCELLED'}
        if event.type in {'RET', 'NUMPAD_ENTER'} and event.value == 'PRESS':
            if self._working is None and len(self._points) > 1:
                try:
                    self._refresh()
                except (RuntimeError, ValueError) as error:
                    self.report({'WARNING'}, str(error))
                    self._finish(restore=True)
                    return {'CANCELLED'}
            changed = self._working is not None
            self._finish()
            return {'FINISHED'} if changed else {'CANCELLED'}

        x, y = event.mouse_x, event.mouse_y
        mouse = Vector((x - self._region.x, y - self._region.y))
        inside = (0 <= mouse.x < self._region.width and 0 <= mouse.y < self._region.height
                  and not any(region.type in {'UI', 'TOOLS'} and region.width > 1
                              and region.x <= x < region.x + region.width
                              and region.y <= y < region.y + region.height for region in self._area.regions))
        if event.type == 'LEFTMOUSE' and event.value == 'RELEASE' and self._dragging:
            self._dragging = False
            return {'RUNNING_MODAL'}
        if not inside:
            return {'PASS_THROUGH'}
        try:
            return self._edit(context, event, mouse)
        except (RuntimeError, ValueError) as error:
            self.report({'WARNING'}, str(error))
            self._finish(restore=True)
            return {'CANCELLED'}

    def _edit(self, context, event, mouse):
        if event.type == 'LEFTMOUSE' and event.value == 'PRESS':
            self._selected = self._nearest_point(mouse, context.preferences.system.ui_scale)
            if self._selected is not None and not event.shift:
                self._dragging = True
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
                self._refresh()
            return {'RUNNING_MODAL'}
        if event.type == 'MOUSEMOVE' and self._dragging:
            if (point := self._hit(mouse)) is not None:
                point[6] = self._points[self._selected][6]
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
