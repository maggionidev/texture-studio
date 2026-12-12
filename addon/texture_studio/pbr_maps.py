# SPDX-License-Identifier: GPL-3.0-or-later

"""Native shader groups that feed imported images into editable Fill Layers."""

import bpy

from . import materials

OWNER = "texture_studio_pbr_maps_owner"


def attached(layer, owner):
    return next((node for node in layer.id_data.nodes if node.type == 'GROUP' and node.get(OWNER) == owner), None)


def owns_input(source, socket):
    return bool(source and socket.is_linked and socket.links[0].from_socket == source.outputs.get(socket.name))


def validate(source, layer):
    if not source:
        return
    channels = {name for name, *_ in materials.CHANNELS}
    if (not source.node_tree or not source.node_tree.is_editable
            or not source.outputs or any(socket.name not in channels for socket in source.outputs)
            or any(not owns_input(source, layer.inputs[socket.name]) for socket in source.outputs)
            or any(link.to_node != layer or not owns_input(source, link.to_socket)
                   for socket in source.outputs for link in socket.links)):
        raise ValueError("Imported texture wiring changed.")


def _math(tree, operation, origin):
    node = tree.nodes.new('ShaderNodeMath')
    node.operation = operation
    node.inputs[0].default_value = 1
    tree.links.new(origin, node.inputs[1])
    return node.outputs[0]


def _output(tree, image, channel, operation):
    if operation in {'RED', 'GREEN', 'BLUE', 'FLIP_GREEN'}:
        separate = tree.nodes.new('ShaderNodeSeparateColor')
        tree.links.new(image.outputs["Color"], separate.inputs["Color"])
        if operation != 'FLIP_GREEN':
            return separate.outputs[operation.title()]
        combine = tree.nodes.new('ShaderNodeCombineColor')
        tree.links.new(separate.outputs["Red"], combine.inputs["Red"])
        tree.links.new(_math(tree, 'SUBTRACT', separate.outputs["Green"]), combine.inputs["Green"])
        tree.links.new(separate.outputs["Blue"], combine.inputs["Blue"])
        return combine.outputs["Color"]
    if channel in {"Base Color", "Normal", "Emission"}:
        return image.outputs["Color"]
    gray = tree.nodes.new('ShaderNodeRGBToBW')
    tree.links.new(image.outputs["Color"], gray.inputs["Color"])
    value = gray.outputs[0]
    return _math(tree, 'SUBTRACT', value) if operation == 'INVERT' else value


def _attach(tree, layer, owner):
    source = layer.id_data.nodes.new('ShaderNodeGroup')
    source.node_tree = tree
    source.label = "Imported PBR Maps"
    source.location = layer.location.x - 300, layer.location.y - 240
    source[OWNER] = owner
    for socket in source.outputs:
        layer.id_data.links.new(socket, layer.inputs[socket.name])
    return source


def add(layer, owner, maps):
    tree = bpy.data.node_groups.new("Texture Studio PBR Maps", 'ShaderNodeTree')
    try:
        coordinates = tree.nodes.new('ShaderNodeTexCoord')
        coordinates.location = (-630, 160)
        output = tree.nodes.new('NodeGroupOutput')
        output.location = (540, 160)
        textures = {}
        for index, (channel, (image, operation)) in enumerate(maps.items()):
            color = channel in {"Base Color", "Normal", "Emission"}
            tree.interface.new_socket(channel, in_out='OUTPUT',
                                      socket_type='NodeSocketColor' if color else 'NodeSocketFloat')
            if image not in textures:
                texture = tree.nodes.new('ShaderNodeTexImage')
                texture.image = image
                texture.label = image.name
                texture.location = (-360, -300 * index)
                tree.links.new(coordinates.outputs["UV"], texture.inputs["Vector"])
                textures[image] = texture
            result = _output(tree, textures[image], channel, operation)
            if result.node != textures[image]:
                result.node.location = (220, -180 * index)
            tree.links.new(result, output.inputs[channel])
        return _attach(tree, layer, owner)
    except Exception:
        if not tree.users:
            bpy.data.node_groups.remove(tree)
        raise


def clone(source, layer, owner):
    return _attach(source.node_tree.copy(), layer, owner)


def remove(source):
    tree = source.node_tree
    source.id_data.nodes.remove(source)
    if not tree.users:
        bpy.data.node_groups.remove(tree)
