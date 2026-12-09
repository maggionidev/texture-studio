# SPDX-License-Identifier: GPL-3.0-or-later

import bpy

from .materials import MASK_PREVIEW


OWNER = "texture_studio_mask_owner"
ROLE = "texture_studio_mask_role"
SOURCE = "texture_studio_mask_source"
PREVIEW_SOCKET = "Texture Studio Mask Preview"
SLOTS = ("A", "B")
COMBINATIONS = (
    ('MULTIPLY', "Multiply", "Keep areas shared by both masks"),
    ('ADD', "Add", "Add the masks and clamp to white"),
    ('SUBTRACT', "Subtract", "Subtract B from A and clamp to black"),
    ('MAXIMUM', "Maximum", "Keep the higher of the two masks"),
)


def attached(layer, owner):
    return next((node for node in layer.id_data.nodes if node.type == 'GROUP'
                 and node.get(OWNER) == owner), None)


def owns_opacity(mask, socket):
    return bool(mask and socket.name == "Opacity" and socket.is_linked
                and socket.links[0].from_socket == mask.outputs.get("Weight"))


def _new(tree, kind, role, x, y):
    node = tree.nodes.new(kind)
    node[ROLE] = role
    node.label = role
    node.location = (x, y)
    return node


def _nodes(mask):
    return {node.get(ROLE): node for node in mask.node_tree.nodes if node.get(ROLE)}


def source_type(mask, slot):
    return mask.node_tree.get(f"{SOURCE}_{slot}", "NONE")


def source_nodes(mask, slot):
    nodes = _nodes(mask)
    return nodes[f"Noise {slot}"], nodes[f"Image {slot}"]


def combination_node(mask):
    return _nodes(mask)["Combine"]


def _route_sources(mask, nodes):
    tree = mask.node_tree
    links = tree.links
    active = []
    for slot in SLOTS:
        mode = source_type(mask, slot)
        sockets = nodes[f"Switch {slot}"].inputs
        inverse = nodes[f"Invert {slot}"].inputs[1]
        if mode == 'NONE':
            for socket in (sockets["A"], inverse):
                if socket.is_linked:
                    links.remove(socket.links[0])
            continue
        source = (nodes[f"Noise {slot}"].outputs["Fac"] if mode == 'NOISE'
                  else nodes[f"Luminance {slot}"].outputs[0])
        links.new(source, sockets["A"])
        links.new(source, inverse)
        active.append(nodes[f"Switch {slot}"].outputs["Result"])

    operation = nodes["Combine"]
    for socket in operation.inputs[:2]:
        if socket.is_linked:
            links.remove(socket.links[0])
    if len(active) == 2:
        for index, output in enumerate(active):
            links.new(output, operation.inputs[index])
        result = operation.outputs[0]
    else:
        result = active[0] if active else nodes["White"].outputs[0]
    links.new(result, nodes["Outputs"].inputs["Mask"])
    links.new(result, nodes["Weight"].inputs[0])


def _make_mask():
    tree = bpy.data.node_groups.new("Texture Studio Mask", 'ShaderNodeTree')
    interface = tree.interface
    opacity = interface.new_socket("Opacity", in_out='INPUT', socket_type='NodeSocketFloat')
    opacity.default_value = 1.0
    opacity.min_value = 0.0
    opacity.max_value = 1.0
    for slot in SLOTS:
        interface.new_socket(f"Invert {slot}", in_out='INPUT', socket_type='NodeSocketBool')
    for name in ("Mask", "Weight"):
        interface.new_socket(name, in_out='OUTPUT', socket_type='NodeSocketFloat')

    inputs = _new(tree, 'NodeGroupInput', "Controls", -860, 420)
    coordinates = _new(tree, 'ShaderNodeTexCoord', "Coordinates", -860, 120)
    outputs = _new(tree, 'NodeGroupOutput', "Outputs", 460, 180)
    weight = _new(tree, 'ShaderNodeMath', "Weight", 220, 30)
    weight.operation = 'MULTIPLY'
    white = _new(tree, 'ShaderNodeValue', "White", -180, -700)
    white.outputs[0].default_value = 1.0
    combination = _new(tree, 'ShaderNodeMath', "Combine", 20, 180)
    combination.operation = 'MULTIPLY'
    combination.use_clamp = True

    link = tree.links.new
    link(inputs.outputs["Opacity"], weight.inputs[1])
    link(weight.outputs[0], outputs.inputs["Weight"])
    for slot, y in zip(SLOTS, (100, -470), strict=True):
        noise = _new(tree, 'ShaderNodeTexNoise', f"Noise {slot}", -650, y)
        noise.inputs["Scale"].default_value = 5.0
        image = _new(tree, 'ShaderNodeTexImage', f"Image {slot}", -650, y - 240)
        luminance = _new(tree, 'ShaderNodeRGBToBW', f"Luminance {slot}", -410, y - 190)
        inverse = _new(tree, 'ShaderNodeMath', f"Invert {slot}", -410, y + 70)
        inverse.operation = 'SUBTRACT'
        inverse.inputs[0].default_value = 1.0
        switch = _new(tree, 'ShaderNodeMix', f"Switch {slot}", -190, y)
        switch.data_type = 'FLOAT'
        link(coordinates.outputs["Generated"], noise.inputs["Vector"])
        link(coordinates.outputs["UV"], image.inputs["Vector"])
        link(image.outputs["Color"], luminance.inputs[0])
        link(inputs.outputs[f"Invert {slot}"], switch.inputs["Factor"])
        link(inverse.outputs[0], switch.inputs["B"])
    return tree


def add(layer, owner):
    opacity = layer.inputs["Opacity"]
    if attached(layer, owner) or opacity.is_linked:
        raise ValueError("This layer already has a mask or a linked opacity.")
    tree = layer.id_data
    mask_tree = _make_mask()
    mask = tree.nodes.new('ShaderNodeGroup')
    mask.node_tree = mask_tree
    mask[OWNER] = owner
    mask.label = "Texture Studio Mask"
    mask.location = (layer.location.x, layer.location.y - 420)
    mask.inputs["Opacity"].default_value = opacity.default_value
    set_source(mask, "A", 'NOISE')
    tree.links.new(mask.outputs["Weight"], opacity)
    return mask


def set_source(mask, slot, mode):
    if slot not in SLOTS or mode not in {'NONE', 'NOISE', 'IMAGE'}:
        raise ValueError("Unknown mask source.")
    nodes = _nodes(mask)
    if mode == 'IMAGE' and nodes[f"Image {slot}"].image is None:
        raise ValueError("Load a mask image first.")
    mask.node_tree[f"{SOURCE}_{slot}"] = mode
    _route_sources(mask, nodes)


def load_image(mask, slot, filepath):
    image = bpy.data.images.load(filepath, check_existing=False)
    texture = source_nodes(mask, slot)[1]
    previous = texture.image
    try:
        if image.source != 'FILE' or not all(image.size):
            raise ValueError("Choose a readable still image.")
        image.colorspace_settings.name = "Non-Color"
        image.pack()
        texture.image = image
        set_source(mask, slot, 'IMAGE')
    except (ValueError, RuntimeError):
        texture.image = previous
        bpy.data.images.remove(image)
        raise


def clone(mask, layer, owner):
    tree = layer.id_data
    copy = tree.nodes.new('ShaderNodeGroup')
    copy.node_tree = mask.node_tree.copy()
    copy[OWNER] = owner
    copy.label = mask.label
    for socket in mask.inputs:
        copy.inputs[socket.name].default_value = socket.default_value
        if socket.is_linked and mask.id_data == tree:
            tree.links.new(socket.links[0].from_socket, copy.inputs[socket.name])
    tree.links.new(copy.outputs["Weight"], layer.inputs["Opacity"])
    return copy


def remove(material, layer, mask):
    if preview_owner(material) == mask.get(OWNER):
        clear_preview(material)
    layer.inputs["Opacity"].default_value = mask.inputs["Opacity"].default_value
    layer.id_data.nodes.remove(mask)


def preview_owner(material):
    tree = material.node_tree
    output = tree.get_output_node('ALL')
    if output and output.inputs["Surface"].is_linked:
        node = output.inputs["Surface"].links[0].from_node
        if node.type == 'MIX_SHADER':
            return node.get(MASK_PREVIEW)
    return None


def show_preview(material, stack, mask):
    clear_preview(material)
    tree = stack.node_tree
    output = next(node for node in tree.nodes if node.type == 'GROUP_OUTPUT' and node.is_active_output)
    if PREVIEW_SOCKET not in output.inputs:
        tree.interface.new_socket(PREVIEW_SOCKET, in_out='OUTPUT', socket_type='NodeSocketFloat')
    tree.links.new(mask.outputs["Mask"], output.inputs[PREVIEW_SOCKET])

    graph = material.node_tree
    surface = graph.get_output_node('ALL').inputs["Surface"]
    original = surface.links[0].from_socket
    emission = _new(graph, 'ShaderNodeEmission', "Mask Preview", -10, -180)
    router = _new(graph, 'ShaderNodeMixShader', "Mask Preview Switch", 155, -40)
    router[MASK_PREVIEW] = mask[OWNER]
    router.inputs[0].default_value = 1.0
    graph.links.new(stack.outputs[PREVIEW_SOCKET], emission.inputs["Color"])
    graph.links.new(original, router.inputs[1])
    graph.links.new(emission.outputs[0], router.inputs[2])
    graph.links.new(router.outputs[0], surface)


def clear_preview(material):
    if not preview_owner(material):
        return
    graph = material.node_tree
    surface = graph.get_output_node('ALL').inputs["Surface"]
    router = surface.links[0].from_node
    original = router.inputs[1]
    if not original.is_linked:
        raise ValueError("Preview wiring changed. Restore the original shader connection.")
    source = original.links[0].from_socket
    preview = router.inputs[2].links[0].from_node if router.inputs[2].is_linked else None
    graph.links.new(source, surface)
    graph.nodes.remove(router)
    if preview is not None and preview.get(ROLE) == "Mask Preview":
        graph.nodes.remove(preview)
