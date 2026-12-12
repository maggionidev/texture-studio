# SPDX-License-Identifier: GPL-3.0-or-later

"""Temporarily suspend material shading while editing layers in a screen."""

import bpy
from bpy.app.handlers import persistent


_paused = {}


def paused(screen):
    return screen in _paused


def _material_views(screen):
    return (
        area.spaces.active for area in screen.areas
        if area.type == 'VIEW_3D' and area.spaces.active.shading.type in {'MATERIAL', 'RENDERED'}
    )


def _restore(screen):
    for space, mode in _paused.pop(screen, ()):
        try:
            if space.shading.type == 'SOLID':
                space.shading.type = mode
        except ReferenceError:
            continue


@persistent
def restore_all(*_args):
    for screen in tuple(_paused):
        _restore(screen)


def register():
    for handlers in (bpy.app.handlers.save_pre, bpy.app.handlers.load_pre):
        if restore_all not in handlers:
            handlers.append(restore_all)


def unregister():
    restore_all()
    for handlers in (bpy.app.handlers.save_pre, bpy.app.handlers.load_pre):
        if restore_all in handlers:
            handlers.remove(restore_all)


class TEXTURE_STUDIO_OT_pause_material_preview(bpy.types.Operator):
    bl_idname = "texture_studio.pause_material_preview"
    bl_label = "Pause Material Preview"

    @classmethod
    def poll(cls, context):
        screen = context.screen
        return screen is not None and (paused(screen) or next(_material_views(screen), None) is not None)

    @classmethod
    def description(cls, context, _properties):
        if paused(context.screen):
            return "Return to material shading and update the preview with all layer edits"
        return "Use Solid shading in this workspace while making several layer edits. Resume to see the material"

    def execute(self, context):
        screen = context.screen
        if paused(screen):
            _restore(screen)
        else:
            views = [(space, space.shading.type) for space in _material_views(screen)]
            _paused[screen] = views
            try:
                for space, _mode in views:
                    space.shading.type = 'SOLID'
            except (RuntimeError, TypeError, ReferenceError) as error:
                _restore(screen)
                self.report({'WARNING'}, str(error))
                return {'CANCELLED'}
        for area in screen.areas:
            area.tag_redraw()
        return {'FINISHED'}
