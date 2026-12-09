# SPDX-License-Identifier: GPL-3.0-or-later

from uuid import uuid4

import bpy

from . import materials


STACK_KEY = "texture_studio_stack_id"
LAYER_ID = "texture_studio_layer_id"
LAYER_ORDER = "texture_studio_order"
ACTIVE_INDEX = "texture_studio_active_layer"
TEMPLATE_KEY = "texture_studio_fill_schema"
FILL_SCHEMA = 1
CHANNEL_NAMES = tuple(channel[0] for channel in materials.CHANNELS)


def _socket(interface, channel, name, direction):
    _, default, maximum, description = channel
    socket = interface.new_socket(
        name, in_out=direction,
        socket_type='NodeSocketColor' if maximum is None else 'NodeSocketFloat',
        description=description,
    )
    if direction == 'INPUT':
        socket.default_value = default
        if maximum is not None:
            socket.min_value = 0.0
            socket.max_value = maximum
    return socket


def _fill_template():
    template = next((group for group in bpy.data.node_groups
                     if group.bl_idname == 'ShaderNodeTree' and group.get(TEMPLATE_KEY) == FILL_SCHEMA), None)
    if template is not None:
        return template

    template = bpy.data.node_groups.new("Texture Studio Fill", 'ShaderNodeTree')
    interface = template.interface
    interface.new_socket("Visible", in_out='INPUT', socket_type='NodeSocketBool').default_value = True
    opacity = interface.new_socket("Opacity", in_out='INPUT', socket_type='NodeSocketFloat')
    opacity.default_value = 1.0
    opacity.min_value = 0.0
    opacity.max_value = 1.0
    for channel in materials.CHANNELS:
        name = channel[0]
        _socket(interface, channel, f"Under {name}", 'INPUT').hide_value = True
        _socket(interface, channel, name, 'INPUT')
        interface.new_socket(f"Use {name}", in_out='INPUT', socket_type='NodeSocketBool').default_value = (
            name == "Base Color"
        )
        _socket(interface, channel, name, 'OUTPUT')

    source = template.nodes.new('NodeGroupInput')
    source.location = (-660, 200)
    output = template.nodes.new('NodeGroupOutput')
    output.location = (460, 200)
    visibility = template.nodes.new('ShaderNodeMath')
    visibility.operation = 'MULTIPLY'
    visibility.location = (-435, 350)
    link = template.links.new
    link(source.outputs["Visible"], visibility.inputs[0])
    link(source.outputs["Opacity"], visibility.inputs[1])
    for index, channel in enumerate(materials.CHANNELS):
        name, _, maximum, _ = channel
        y = 80 - 235 * index
        weight = template.nodes.new('ShaderNodeMath')
        weight.operation = 'MULTIPLY'
        weight.location = (-225, y)
        link(visibility.outputs[0], weight.inputs[0])
        link(source.outputs[f"Use {name}"], weight.inputs[1])
        mix = template.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA' if maximum is None else 'FLOAT'
        mix.location = (35, y)
        mix_inputs = {socket.name: socket for socket in mix.inputs if socket.enabled}
        link(weight.outputs[0], mix_inputs["Factor"])
        link(source.outputs[f"Under {name}"], mix_inputs["A"])
        link(source.outputs[name], mix_inputs["B"])
        link(next(socket for socket in mix.outputs if socket.enabled), output.inputs[name])
    template[TEMPLATE_KEY] = FILL_SCHEMA
    return template


def is_layer(node):
    return node.type == 'GROUP' and bool(node.get(LAYER_ID))


def ordered(tree):
    return sorted((node for node in tree.nodes if is_layer(node)), key=lambda node: node[LAYER_ORDER])


def active(material, tree):
    index = getattr(material, ACTIVE_INDEX)
    if index < len(tree.nodes) and is_layer(tree.nodes[index]):
        return tree.nodes[index]
    return None


def _select(material, tree, node):
    setattr(material, ACTIVE_INDEX, tree.nodes.find(node.name) if node is not None else 0)


def _stack_output(tree):
    return next((node for node in tree.nodes if node.type == 'GROUP_OUTPUT' and node.is_active_output), None)


def _connections(tree, order):
    source = next((node for node in tree.nodes if node.type == 'GROUP_INPUT' and node.get(STACK_KEY)), None)
    output = _stack_output(tree)
    if source is None or output is None or not output.get(STACK_KEY):
        raise ValueError("Layer stack inputs or output changed.")
    for node in order:
        for name in CHANNEL_NAMES:
            yield source.outputs[name], node.inputs[f"Under {name}"]
        source = node
    for name in CHANNEL_NAMES:
        yield source.outputs[name], output.inputs[name]


def _tree_links(tree):
    return {link.to_socket: link for link in tree.links}


def _sync(tree, order):
    links = _tree_links(tree)
    for index, node in enumerate(order):
        node[LAYER_ORDER] = index
        node.location = (index * 260, 0)
    for source, target in _connections(tree, order):
        previous = links.get(target)
        if previous is None or previous.from_socket != source:
            tree.links.new(source, target)
    _stack_output(tree).location = (len(order) * 260, 0)


def inspect(material):
    """Return the managed shader, its layer stack node, and an editing conflict, if any."""
    shader = materials.editable_group(material)
    if shader is None:
        return None, None, "Managed shader changed or unavailable."
    stack_id = material.get(STACK_KEY)
    if not stack_id:
        if any(shader.inputs[name].is_linked for name in CHANNEL_NAMES):
            return shader, None, "Layer setup requires unlinked PBR inputs."
        return shader, None, None

    base_links = _tree_links(material.node_tree)
    first = base_links.get(shader.inputs[CHANNEL_NAMES[0]])
    stack = first.from_node if first is not None else None
    if stack is None or stack.type != 'GROUP' or not stack.node_tree or stack.node_tree.get(STACK_KEY) != stack_id:
        return shader, None, "Managed layer stack connection changed."
    tree = stack.node_tree
    try:
        for name in CHANNEL_NAMES:
            link = base_links.get(shader.inputs[name])
            if link is None or link.from_socket != stack.outputs[name]:
                return shader, stack, "Managed layer stack connection changed."
        nodes = ordered(tree)
        for node in nodes:
            if not node.node_tree or node.node_tree.get(TEMPLATE_KEY) != FILL_SCHEMA:
                return shader, stack, "A Fill Layer group changed."
        links = _tree_links(tree)
        if any(target not in links or links[target].from_socket != source
               for source, target in _connections(tree, nodes)):
            return shader, stack, "Layer stack wiring changed."
    except (KeyError, ValueError):
        return shader, stack, "Layer stack interface changed."
    if not tree.is_editable or tree.users > 1:
        return shader, stack, "Layer stack is shared or read-only."
    return shader, stack, None


def _create_stack(material, shader):
    tree = bpy.data.node_groups.new("Texture Studio Layers", 'ShaderNodeTree')
    stack = None
    try:
        tree[STACK_KEY] = uuid4().hex
        for channel in materials.CHANNELS:
            _socket(tree.interface, channel, channel[0], 'INPUT')
            _socket(tree.interface, channel, channel[0], 'OUTPUT')
        source = tree.nodes.new('NodeGroupInput')
        source[STACK_KEY] = True
        source.location = (-245, 0)
        output = tree.nodes.new('NodeGroupOutput')
        output[STACK_KEY] = True
        output.location = (260, 0)
        _sync(tree, [])
        stack = material.node_tree.nodes.new('ShaderNodeGroup')
        stack.node_tree = tree
        stack.label = "Texture Studio Layers"
        stack.location = (shader.location.x - 260, shader.location.y)
        stack.width = 210
        for name in CHANNEL_NAMES:
            stack.inputs[name].default_value = shader.inputs[name].default_value
            material.node_tree.links.new(stack.outputs[name], shader.inputs[name])
        material[STACK_KEY] = tree[STACK_KEY]
    except Exception:
        if stack is not None:
            material.node_tree.nodes.remove(stack)
        bpy.data.node_groups.remove(tree)
        raise
    return stack


def _add_node(tree, template, label):
    node = tree.nodes.new('ShaderNodeGroup')
    node.node_tree = template
    node[LAYER_ID] = uuid4().hex
    node.label = label
    node.width = 220
    return node


def edit(material, action):
    shader, stack, conflict = inspect(material)
    if conflict:
        raise ValueError(conflict)
    if stack is None:
        if action != 'ADD':
            raise ValueError("Create a Fill Layer first.")
        template = _fill_template()
        stack = _create_stack(material, shader)
    elif action == 'ADD':
        template = _fill_template()

    tree = stack.node_tree
    nodes = ordered(tree)
    node = active(material, tree)
    if action == 'ADD':
        index = nodes.index(node) + 1 if node is not None else len(nodes)
        node = _add_node(tree, template, "Fill Layer")
        nodes.insert(index, node)
    elif node is None:
        raise ValueError("Select a Fill Layer first.")
    else:
        index = nodes.index(node)
        if action == 'DUPLICATE':
            original = node
            node = _add_node(tree, original.node_tree, f"{original.label} Copy")
            for source in original.inputs:
                if source.name.startswith("Under "):
                    continue
                target = node.inputs[source.name]
                target.default_value = source.default_value
                if source.is_linked:
                    tree.links.new(source.links[0].from_socket, target)
            nodes.insert(index + 1, node)
        elif action == 'REMOVE':
            nodes.pop(index)
            tree.nodes.remove(node)
            node = nodes[min(index, len(nodes) - 1)] if nodes else None
        else:
            target = index + (1 if action == 'UP' else -1)
            if not 0 <= target < len(nodes):
                raise ValueError("The layer is already at the edge of the stack.")
            nodes[index], nodes[target] = nodes[target], nodes[index]
    _sync(tree, nodes)
    _select(material, tree, node)
    return node
