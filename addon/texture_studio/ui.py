# SPDX-License-Identifier: GPL-3.0-or-later

import bpy

from . import layers, materials


class TextureStudioSection:
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Texture Studio"

    def draw(self, context):
        self.layout.label(text=self.status)


class TEXTURE_STUDIO_UL_fill_layers(bpy.types.UIList):
    def filter_items(self, context, data, propname):
        nodes = getattr(data, propname)
        flags = [self.bitflag_filter_item if layers.is_layer(node) else 0 for node in nodes]
        indices = sorted(range(len(nodes)), key=lambda i: -nodes[i].get(layers.LAYER_ORDER, -1))
        positions = [0] * len(nodes)
        for position, index in enumerate(indices):
            positions[index] = position
        return flags, positions

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        if not layers.is_layer(item):
            return
        row = layout.row(align=True)
        socket = item.inputs["Visible"]
        row.prop(socket, "default_value", text="", emboss=False,
                 icon='HIDE_OFF' if socket.default_value else 'HIDE_ON')
        row.prop(item, "label", text="", emboss=False)


def _draw_base(layout, node):
    channels = layout.column(align=True)
    channels.use_property_split = True
    channels.use_property_decorate = False
    for label, _, maximum, _ in materials.CHANNELS:
        socket = node.inputs[label]
        if socket.is_linked:
            channels.label(text=f"{label} is linked", icon='LINKED')
        else:
            display = "Strength" if label == "Emission Strength" else label
            channels.prop(socket, "default_value", text=display, slider=maximum == 1.0)


def _draw_stack(layout, material, stack):
    tree = stack.node_tree
    node = layers.active(material, tree)
    row = layout.row()
    row.template_list("TEXTURE_STUDIO_UL_fill_layers", "", tree, "nodes", material,
                      layers.ACTIVE_INDEX, rows=3, maxrows=6)
    tools = row.column(align=True)
    tools.operator("texture_studio.edit_layers", text="", icon='ADD').action = 'ADD'
    selection = tools.column(align=True)
    selection.enabled = node is not None
    selection.operator("texture_studio.edit_layers", text="", icon='REMOVE').action = 'REMOVE'
    selection.operator("texture_studio.edit_layers", text="", icon='DUPLICATE').action = 'DUPLICATE'
    selection.separator()
    order = layers.ordered(tree)
    up = selection.row()
    up.enabled = node is not None and node != order[-1]
    up.operator("texture_studio.edit_layers", text="", icon='TRIA_UP').action = 'UP'
    down = selection.row()
    down.enabled = node is not None and node != order[0]
    down.operator("texture_studio.edit_layers", text="", icon='TRIA_DOWN').action = 'DOWN'

    if node is not None:
        layout.prop(node.inputs["Opacity"], "default_value", text="Opacity", slider=True)
        for name in layers.CHANNEL_NAMES:
            channel = layout.row(align=True)
            enabled = node.inputs[f"Use {name}"]
            channel.prop(enabled, "default_value", text="Strength" if name == "Emission Strength" else name)
            value = channel.row()
            value.enabled = enabled.default_value
            socket = node.inputs[name]
            if socket.is_linked:
                value.label(text="Linked", icon='LINKED')
            else:
                value.prop(socket, "default_value", text="")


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
        shader, stack, conflict = layers.inspect(material)
        if conflict:
            layout.label(text=conflict, icon='ERROR')
        elif stack is None:
            layout.operator("texture_studio.edit_layers", text="Add Fill Layer", icon='ADD').action = 'ADD'
        else:
            _draw_stack(layout, material, stack)
        if shader is not None and stack is None:
            layout.label(text="Base Material")
            _draw_base(layout, shader)
        elif stack is not None:
            header, body = layout.panel("texture_studio_base_material", default_closed=True)
            header.label(text="Base Material")
            if body is not None:
                _draw_base(body, stack)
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

CLASSES = (TEXTURE_STUDIO_UL_fill_layers, *PANELS)
