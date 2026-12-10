# SPDX-License-Identifier: GPL-3.0-or-later

import bpy


OWNER = "texture_studio_procedural_owner"
AUTO_HEIGHT = "texture_studio_auto_height"
PATTERNS = {
    'NOISE': ("Noise", 'ShaderNodeTexNoise', "Fac", ("Scale", "Detail", "Roughness", "Lacunarity", "Distortion")),
    'VORONOI': ("Voronoi", 'ShaderNodeTexVoronoi', "Distance", ("Scale", "Detail", "Roughness", "Randomness")),
    'WAVE': ("Wave", 'ShaderNodeTexWave', "Fac", ("Scale", "Distortion", "Detail", "Detail Scale", "Phase Offset")),
    'BRICK': ("Brick", 'ShaderNodeTexBrick', "Color", ("Scale", "Mortar Size", "Mortar Smooth", "Brick Width", "Row Height")),
    'GRADIENT': ("Gradient", 'ShaderNodeTexGradient', "Fac", ()),
    'WHITE_NOISE': ("White Noise", 'ShaderNodeTexWhiteNoise', "Value", ()),
    'CHECKER': ("Checker", 'ShaderNodeTexChecker', "Fac", ("Scale",)),
    'MAGIC': ("Magic", 'ShaderNodeTexMagic', "Fac", ("Scale", "Distortion")),
}
PROJECTIONS = ("Generated", "UV", "Object")
TEXTURE_PROPERTIES = {
    'VORONOI': (("distance", "Metric"),),
    'WAVE': (("wave_type", "Shape"), ("wave_profile", "Profile")),
    'GRADIENT': (("gradient_type", "Shape"),),
    'MAGIC': (("turbulence_depth", "Depth"),),
}
REQUIRED_NODES = {
    "Pattern", "Coordinates", "Mapping", "Center", "Contrast", "Intensity",
    "Color Ramp", "Relief", "Cell Scale", "Cells", "Procedural Output",
}


def attached(layer, owner):
    return next((node for node in layer.id_data.nodes if node.type == 'GROUP'
                 and node.get(OWNER) == owner), None)


def owns_input(source, socket):
    return (source is not None and socket.is_linked
            and socket.links[0].from_socket == source.outputs.get(socket.name))


def inspect(source, layer):
    if source is None:
        if layer.inputs["Base Color"].is_linked:
            return "Base Color has an external link."
    elif (source.node_tree is None or not source.node_tree.is_editable or source.node_tree.users != 1
          or {node.name for node in source.node_tree.nodes} != REQUIRED_NODES
          or source.node_tree.nodes["Pattern"].get("pattern") not in PATTERNS
          or not owns_input(source, layer.inputs["Base Color"])
          or any(link.from_node == source and (
              link.to_node != layer or link.to_socket.name not in {"Base Color", "Height"}
              or not owns_input(source, link.to_socket)
          ) for link in layer.id_data.links)):
        return "Procedural wiring changed or is shared."
    return None


def _node(tree, kind, name, x, y=0):
    node = tree.nodes.new(kind)
    node.name = node.label = name
    node.location = (x, y)
    return node


def _math(tree, name, operation, x, y=0):
    node = _node(tree, 'ShaderNodeMath', name, x, y)
    node.operation = operation
    return node


def projection(tree):
    socket = tree.nodes["Mapping"].inputs["Vector"]
    return socket.links[0].from_socket.name if socket.is_linked else ""


def set_projection(tree, value):
    if value not in PROJECTIONS:
        raise ValueError("Unknown procedural coordinates.")
    mapping = tree.nodes["Mapping"].inputs["Vector"]
    output = tree.nodes["Coordinates"].outputs[value]
    if mapping.is_linked and mapping.links[0].from_node != output.node:
        raise ValueError("Mapping has an external link.")
    if not mapping.is_linked or mapping.links[0].from_socket != output:
        tree.links.new(output, mapping)


def set_pattern(tree, pattern):
    label, node_type, output_name, _ = PATTERNS[pattern]
    old = tree.nodes.get("Pattern")
    if old is not None and old.bl_idname == node_type:
        return
    node = _node(tree, node_type, label, -350)
    try:
        center = tree.nodes["Center"].inputs[0]
        if old is not None and (len(old.outputs[PATTERNS[old["pattern"]][2]].links) != 1
                                or not center.is_linked or center.links[0].from_node != old
                                or any(link.from_node == old and link.to_socket != center for link in tree.links)):
            raise ValueError("Pattern has an external link or its output was changed.")
        if pattern == 'BRICK':
            node.inputs["Color1"].default_value = (0.3, 0.3, 0.3, 1)
            node.inputs["Color2"].default_value = (1, 1, 1, 1)
            node.inputs["Mortar"].default_value = (0, 0, 0, 1)
        vector = tree.nodes["Cells"] if pattern == 'WHITE_NOISE' else tree.nodes["Mapping"]
        tree.links.new(vector.outputs["Vector"], node.inputs["Vector"])
        tree.links.new(node.outputs[output_name], center)
    except Exception:
        tree.nodes.remove(node)
        raise
    if old is not None:
        tree.nodes.remove(old)
    node.name = "Pattern"
    node["pattern"] = pattern


def _build(tree, pattern):
    tree.interface.new_socket("Base Color", in_out='OUTPUT', socket_type='NodeSocketColor')
    tree.interface.new_socket("Height", in_out='OUTPUT', socket_type='NodeSocketFloat')
    _node(tree, 'ShaderNodeTexCoord', "Coordinates", -850)
    mapping = _node(tree, 'ShaderNodeMapping', "Mapping", -610)
    mapping.vector_type = 'POINT'
    center = _math(tree, "Center", 'SUBTRACT', -125)
    center.inputs[1].default_value = 0.5
    contrast = _math(tree, "Contrast", 'MULTIPLY_ADD', 60)
    contrast.inputs[1].default_value = 1
    contrast.inputs[2].default_value = 0.5
    intensity = _math(tree, "Intensity", 'MULTIPLY', 245)
    intensity.inputs[1].default_value = 1
    intensity.use_clamp = True
    ramp = _node(tree, 'ShaderNodeValToRGB', "Color Ramp", 450)
    relief = _math(tree, "Relief", 'MULTIPLY', 450, -240)
    relief.inputs[1].default_value = 0.1
    relief.use_clamp = True
    output = _node(tree, 'NodeGroupOutput', "Procedural Output", 760)
    link = tree.links.new
    cell_scale = _node(tree, 'ShaderNodeVectorMath', "Cell Scale", -610, -440)
    cell_scale.operation = 'SCALE'
    cell_scale.inputs["Scale"].default_value = 32
    cells = _node(tree, 'ShaderNodeVectorMath', "Cells", -410, -440)
    cells.operation = 'FLOOR'
    link(mapping.outputs["Vector"], cell_scale.inputs[0])
    link(cell_scale.outputs["Vector"], cells.inputs[0])
    link(center.outputs[0], contrast.inputs[0])
    link(contrast.outputs[0], intensity.inputs[0])
    link(intensity.outputs[0], ramp.inputs["Fac"])
    link(intensity.outputs[0], relief.inputs[0])
    link(ramp.outputs["Color"], output.inputs["Base Color"])
    link(relief.outputs[0], output.inputs["Height"])
    set_projection(tree, "Generated")
    set_pattern(tree, pattern)


def add(layer, owner, pattern):
    graph = layer.id_data
    tree = bpy.data.node_groups.new("Texture Studio Procedural", 'ShaderNodeTree')
    node = None
    try:
        _build(tree, pattern)
        node = _node(graph, 'ShaderNodeGroup', "Procedural", layer.location.x, layer.location.y - 440)
        node.node_tree = tree
        node[OWNER] = owner
        graph.links.new(node.outputs["Base Color"], layer.inputs["Base Color"])
    except Exception:
        if node is not None:
            graph.nodes.remove(node)
        bpy.data.node_groups.remove(tree)
        raise
    return node


def clone(source, original, layer, owner):
    graph = layer.id_data
    node = _node(graph, 'ShaderNodeGroup', "Procedural", layer.location.x, layer.location.y - 440)
    node.node_tree = source.node_tree.copy()
    node[OWNER] = owner
    if source.get(AUTO_HEIGHT):
        node[AUTO_HEIGHT] = True
    for name in ("Base Color", "Height"):
        if owns_input(source, original.inputs[name]):
            graph.links.new(node.outputs[name], layer.inputs[name])


def remove(source):
    tree = source.node_tree
    source.id_data.nodes.remove(source)
    if tree is not None and not tree.users:
        bpy.data.node_groups.remove(tree)


def set_relief(source, layer, enabled):
    socket = layer.inputs["Height"]
    if owns_input(source, socket):
        if not enabled:
            layer.id_data.links.remove(socket.links[0])
    elif socket.is_linked:
        raise ValueError("Height has an external link.")
    elif enabled:
        layer.id_data.links.new(source.outputs["Height"], socket)
