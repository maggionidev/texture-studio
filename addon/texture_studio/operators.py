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
    bl_label = "Edit Layers"
    bl_options = {'REGISTER', 'UNDO'}

    action: bpy.props.EnumProperty(
        items=[
            ('ADD', "Add Fill Layer", "Create a Fill Layer"),
            ('ADD_GROUP', "Add Group", "Create a top-level layer group"),
            ('REMOVE', "Remove", "Remove the selected layer or dissolve the group, keeping its layers"),
            ('DUPLICATE', "Duplicate", "Duplicate the selected layer or group and its contents"),
            ('UP', "Move Up", "Raise the selected layer in the stack"),
            ('DOWN', "Move Down", "Lower the selected layer in the stack"),
            ('REPARENT', "Move to Group", "Move the selected Fill Layer into a group or to the top level"),
        ],
    )
    destination: bpy.props.StringProperty(options={'HIDDEN', 'SKIP_SAVE'})

    @classmethod
    def poll(cls, context):
        obj = context.object
        return materials.can_edit(obj) and materials.is_managed(obj.active_material)

    @classmethod
    def description(cls, context, properties):
        return cls.bl_rna.properties["action"].enum_items[properties.action].description

    def execute(self, context):
        try:
            layers.edit(context.object.active_material, self.action, self.destination)
        except (ValueError, RuntimeError) as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        return {'FINISHED'}


class TEXTURE_STUDIO_OT_copy_layer_to_material(bpy.types.Operator):
    bl_idname = "texture_studio.copy_layer_to_material"
    bl_label = "Copy to Material"
    bl_description = "Copy the selected layer or group into another Texture Studio material"
    bl_options = {'REGISTER', 'UNDO'}

    target: bpy.props.StringProperty(name="Material", options={'SKIP_SAVE'})

    @classmethod
    def poll(cls, context):
        return TEXTURE_STUDIO_OT_edit_layers.poll(context)

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        self.layout.prop_search(self, "target", bpy.data, "materials")

    def execute(self, context):
        try:
            layers.copy_to_material(context.object.active_material, bpy.data.materials.get(self.target))
        except (ValueError, RuntimeError) as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        return {'FINISHED'}


OPERATORS = (
    TEXTURE_STUDIO_OT_create_material,
    TEXTURE_STUDIO_OT_restore_material,
    TEXTURE_STUDIO_OT_edit_layers,
    TEXTURE_STUDIO_OT_copy_layer_to_material,
)
