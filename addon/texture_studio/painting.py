# SPDX-License-Identifier: GPL-3.0-or-later

import bpy
from bpy.app.handlers import persistent

from . import blends


IMAGE_NODE = "Texture Studio Paint Image"
UV_NODE = "Texture Studio Paint UV"
PAINT_IMAGE = "texture_studio_paint_image"
RESOLUTIONS = tuple((str(size), str(size), "") for size in (256, 512, 1024, 2048))


def image_node(layer):
    if layer is not None and layer.node_tree is not None:
        node = layer.node_tree.nodes.get(IMAGE_NODE)
        if node is not None and node.type == 'TEX_IMAGE' and node.image and node.image.get(PAINT_IMAGE):
            return node
    return None


def make_template(fill, resolution, uv_name):
    tree = fill.copy()
    tree.name = "Texture Studio Paint"
    del tree[blends.DEFAULT_TEMPLATE]
    image = None
    try:
        image = bpy.data.images.new("Paint Layer · Base Color", resolution, resolution, alpha=True)
        image[PAINT_IMAGE] = True
        image.generated_color = (0, 0, 0, 0)
        image.alpha_mode = 'STRAIGHT'
        image.colorspace_settings.name = 'sRGB'
        texture = tree.nodes.new('ShaderNodeTexImage')
        texture.name = IMAGE_NODE
        texture.image = image
        texture.location = (-690, 530)
        uv = tree.nodes.new('ShaderNodeUVMap')
        uv.name = UV_NODE
        uv.uv_map = uv_name
        uv.location = (-910, 530)
        tree.links.new(uv.outputs["UV"], texture.inputs["Vector"])

        mix = next(node for node in tree.nodes if node.get(blends.CHANNEL) == "Base Color")
        inputs = {socket.name: socket for socket in mix.inputs if socket.enabled}
        weight = tree.nodes.new('ShaderNodeMath')
        weight.operation = 'MULTIPLY'
        weight.location = (-155, 530)
        tree.links.new(inputs["Factor"].links[0].from_socket, weight.inputs[0])
        tree.links.new(texture.outputs["Alpha"], weight.inputs[1])
        tree.links.new(weight.outputs[0], inputs["Factor"])
        tree.links.new(texture.outputs["Color"], inputs["B"])
        return tree
    except Exception:
        bpy.data.node_groups.remove(tree)
        if image is not None:
            bpy.data.images.remove(image)
        raise


def duplicate(tree):
    copied = tree.copy()
    texture = copied.nodes[IMAGE_NODE]
    source = texture.image
    copied_image = source.copy()
    # Image.copy() may read the packed source instead of the edited pixel buffer.
    if source.is_dirty or not source.packed_file:
        from array import array

        pixels = array('f', [0.0]) * len(source.pixels)
        source.pixels.foreach_get(pixels)
        texture.image = copied_image
        copied_image.pixels.foreach_set(pixels)
        copied_image.update()
        copied_image.pack()
    texture.image = copied_image
    return copied


def pack(image):
    if image.is_dirty or not image.packed_file:
        image.pack()


@persistent
def pack_on_save(_filepath):
    for image in bpy.data.images:
        if image.users and image.get(PAINT_IMAGE):
            try:
                pack(image)
            except RuntimeError as error:
                print(f"Texture Studio could not pack {image.name}: {error}")


def can_paint_mesh(obj):
    # Material paint projects onto each visible face's material paint slot.
    return all(face.material_index == obj.active_material_index for face in obj.data.polygons)


def select_target(context, material, layer):
    texture = image_node(layer)
    if texture is None:
        return False
    obj = context.object
    uv = texture.id_data.nodes[UV_NODE].uv_map
    if (obj is None or obj.active_material != material or uv not in obj.data.uv_layers
            or not can_paint_mesh(obj)):
        return False
    index = next((i for i, image in enumerate(material.texture_paint_images)
                  if image == texture.image), None)
    if index is None:
        return False
    # Blender rebuilds paint slots from the active nodes after shader updates.
    stack = next((node for node in material.node_tree.nodes
                  if node.type == 'GROUP' and node.node_tree == layer.id_data), None)
    if stack is None:
        return False
    material.node_tree.nodes.active = stack
    stack.node_tree.nodes.active = layer
    layer.node_tree.nodes.active = texture
    context.tool_settings.image_paint.mode = 'MATERIAL'
    material.paint_active_slot = index
    return True


def paint_editors(screen):
    if screen is not None:
        for area in screen.areas:
            if area.type == 'IMAGE_EDITOR':
                editor = area.spaces.active
                if editor.mode == 'PAINT' and editor.image and editor.image.get(PAINT_IMAGE):
                    yield editor


def selection_changed(material, context, layer, editors):
    obj = context.object
    if obj.mode == 'TEXTURE_PAINT' and not select_target(context, material, layer):
        bpy.ops.object.mode_set(mode='OBJECT')
    texture = image_node(layer)
    for editor in editors:
        if texture:
            editor.image = texture.image
        else:
            editor.mode = 'VIEW'
