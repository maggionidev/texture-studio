# SPDX-License-Identifier: GPL-3.0-or-later

import bpy

from . import layers, materials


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


class TEXTURE_STUDIO_OT_edit_layers(bpy.types.Operator):
    bl_idname = "texture_studio.edit_layers"
    bl_label = "Edit Fill Layers"
    bl_options = {'REGISTER', 'UNDO'}

    action: bpy.props.EnumProperty(
        items=[
            ('ADD', "Add Fill Layer", "Create a Fill Layer"),
            ('REMOVE', "Remove", "Remove the selected layer"),
            ('DUPLICATE', "Duplicate", "Duplicate the selected layer and its settings"),
            ('UP', "Move Up", "Raise the selected layer in the stack"),
            ('DOWN', "Move Down", "Lower the selected layer in the stack"),
        ],
    )

    @classmethod
    def poll(cls, context):
        obj = context.object
        return materials.can_edit(obj) and materials.is_managed(obj.active_material)

    @classmethod
    def description(cls, context, properties):
        return cls.bl_rna.properties["action"].enum_items[properties.action].description

    def execute(self, context):
        try:
            layers.edit(context.object.active_material, self.action)
        except (ValueError, RuntimeError) as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        return {'FINISHED'}


OPERATORS = (
    TEXTURE_STUDIO_OT_create_material,
    TEXTURE_STUDIO_OT_restore_material,
    TEXTURE_STUDIO_OT_edit_layers,
)
