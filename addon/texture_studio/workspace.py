# SPDX-License-Identifier: GPL-3.0-or-later

from pathlib import Path

import bpy


NAME = "Texture Studio"
MARKER = "texture_studio_workspace"


def is_texture_studio(workspace):
    return workspace is not None and bool(workspace.get(MARKER))


class TEXTURE_STUDIO_OT_open_workspace(bpy.types.Operator):
    bl_idname = "texture_studio.open_workspace"
    bl_label = "Open Texture Studio Workspace"
    bl_description = "Open the Texture Studio layout in this window"

    @classmethod
    def poll(cls, context):
        return context.window is not None and not bpy.app.background

    def execute(self, context):
        window = context.window
        if is_texture_studio(window.workspace):
            return {'FINISHED'}
        target = next((entry for entry in bpy.data.workspaces if is_texture_studio(entry)), None)
        if target is not None:
            window.workspace = target
            return {'FINISHED'}

        path = Path(__file__).parent / "assets" / "workspace.blend"
        if not path.is_file():
            self.report({'ERROR'}, "The Texture Studio workspace template is missing.")
            return {'CANCELLED'}
        try:
            return bpy.ops.workspace.append_activate(idname=NAME, filepath=str(path))
        except RuntimeError as error:
            self.report({'ERROR'}, str(error))
            return {'CANCELLED'}
