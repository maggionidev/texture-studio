# SPDX-License-Identifier: GPL-3.0-or-later

import bpy


class TextureStudioSection:
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Texture Studio"

    def draw(self, context):
        self.layout.label(text=self.status)


class TEXTURE_STUDIO_PT_layers(TextureStudioSection, bpy.types.Panel):
    bl_label = "Layers"
    bl_order = 0
    status = "Layer editing is planned."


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
