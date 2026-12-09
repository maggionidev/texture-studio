# SPDX-License-Identifier: GPL-3.0-or-later

import bpy

from . import materials


class TEXTURE_STUDIO_OT_create_material(bpy.types.Operator):
    bl_idname = "texture_studio.create_material"
    bl_label = "Create PBR Material"
    bl_description = "Create a Texture Studio material in the active slot and keep its previous assignment"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        obj = context.object
        return materials.can_edit(obj) and not materials.is_managed(obj.active_material)

    def execute(self, context):
        try:
            materials.create_material(context.object)
        except (ValueError, RuntimeError) as error:
            self.report({'ERROR'}, str(error))
            return {'CANCELLED'}
        return {'FINISHED'}


class TEXTURE_STUDIO_OT_restore_material(bpy.types.Operator):
    bl_idname = "texture_studio.restore_material"
    bl_label = "Restore Previous Material"
    bl_description = "Restore the previous assignment of the active material slot"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        obj = context.object
        return materials.can_edit(obj) and materials.restore_record(obj) is not None

    def execute(self, context):
        try:
            materials.restore_material(context.object)
        except (ValueError, RuntimeError) as error:
            self.report({'ERROR'}, str(error))
            return {'CANCELLED'}
        return {'FINISHED'}


OPERATORS = (TEXTURE_STUDIO_OT_create_material, TEXTURE_STUDIO_OT_restore_material)
