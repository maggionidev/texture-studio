# SPDX-License-Identifier: GPL-3.0-or-later

import bpy

from . import materials


class TextureStudioSection:
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Texture Studio"

    def draw(self, context):
        self.layout.label(text=self.status)


class TEXTURE_STUDIO_PT_layers(TextureStudioSection, bpy.types.Panel):
    bl_label = "Layers"
    bl_order = 0

    def draw(self, context):
        layout = self.layout
        obj = context.object
        if not materials.can_edit(obj):
            layout.label(text="Select an editable mesh in Object Mode.", icon='INFO')
            return

        material = obj.active_material
        if not materials.is_managed(material):
            layout.operator("texture_studio.create_material", icon='MATERIAL')
            return

        layout.label(text=material.name, icon='MATERIAL')
        group = materials.editable_group(material)
        if group is None:
            layout.label(text="Managed shader changed or unavailable.", icon='ERROR')
        else:
            channels = layout.column(align=True)
            channels.use_property_split = True
            channels.use_property_decorate = False
            for label, _, maximum, _ in materials.CHANNELS:
                socket = group.inputs[label]
                if socket.is_linked:
                    channels.label(text=f"{label} is linked", icon='LINKED')
                else:
                    display_name = "Strength" if label == "Emission Strength" else label
                    channels.prop(socket, "default_value", text=display_name, slider=maximum == 1.0)
        if materials.restore_record(obj) is not None:
            layout.separator()
            layout.operator("texture_studio.restore_material", icon='LOOP_BACK')


class TEXTURE_STUDIO_PT_procedural(TextureStudioSection, bpy.types.Panel):
    bl_label = "Procedural"
    bl_order = 1
    status = "Procedural textures are planned."


class TEXTURE_STUDIO_PT_library(TextureStudioSection, bpy.types.Panel):
    bl_label = "Library"
    bl_order = 2
    status = "The local library is planned."


class TEXTURE_STUDIO_PT_bake(TextureStudioSection, bpy.types.Panel):
    bl_label = "Bake"
    bl_order = 3
    status = "PBR map baking is planned."


PANELS = (
    TEXTURE_STUDIO_PT_layers,
    TEXTURE_STUDIO_PT_procedural,
    TEXTURE_STUDIO_PT_library,
    TEXTURE_STUDIO_PT_bake,
)
