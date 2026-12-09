# SPDX-License-Identifier: GPL-3.0-or-later

CHANNEL = "texture_studio_blend_channel"
MODE = "texture_studio_blend_mode"
SCALAR = "texture_studio_scalar_blend"
CLAMP = "texture_studio_scalar_clamp"
DEFAULT_TEMPLATE = "texture_studio_default_fill"

NORMAL = ('MIX', "Normal", "Mix the upper channel with the channel underneath")
SCALAR_MODES = (
    NORMAL,
    ('MULTIPLY', "Multiply", "Multiply the lower and upper values"),
    ('ADD', "Add", "Add the upper value to the lower value"),
    ('SUBTRACT', "Subtract", "Subtract the upper value from the lower value"),
)
COLOR_MODES = (
    *SCALAR_MODES,
    ('SCREEN', "Screen", "Combine the inverse colors to lighten the result"),
    ('OVERLAY', "Overlay", "Multiply or screen according to the color underneath"),
)
NORMAL_MODES = (NORMAL, ('DETAIL', "Detail (RNM)", "Reorient the detail normal over the base normal"))


def choices(channel):
    if channel == "Normal":
        return NORMAL_MODES
    if channel in {"Base Color", "Emission"}:
        return COLOR_MODES
    return SCALAR_MODES


def _mixer(tree, channel):
    return next((node for node in tree.nodes if node.get(CHANNEL) == channel), None)


def mode(tree, channel):
    mixer = _mixer(tree, channel)
    return mixer.get(MODE, 'MIX') if mixer is not None else 'MIX'


def _enabled_inputs(node):
    return {socket.name: socket for socket in node.inputs if socket.enabled}


def _assign(tree, value, socket):
    if isinstance(value, (int, float, tuple)):
        socket.default_value = value
    else:
        tree.links.new(value, socket)


def _vector(tree, frame, operation, a, b=None):
    node = tree.nodes.new('ShaderNodeVectorMath')
    node.operation = operation
    node.parent = frame
    index = frame.get("layout_index", 0)
    node.location = ((index // 8) * 195, -(index % 8) * 130)
    frame["layout_index"] = index + 1
    _assign(tree, a, node.inputs[0])
    if b is not None:
        _assign(tree, b, node.inputs["Scale"] if operation == 'SCALE' else node.inputs[1])
    return node.outputs["Value" if operation in {'DOT_PRODUCT', 'LENGTH'} else "Vector"]


def _unit(tree, frame, value):
    length = _vector(tree, frame, 'LENGTH', value)
    zero = tree.nodes.new('ShaderNodeMath')
    zero.operation = 'LESS_THAN'
    zero.parent = frame
    zero.location = (-180, -390 - 160 * frame.get("layout_index", 0) // 8)
    zero.inputs[1].default_value = 1e-6
    tree.links.new(length, zero.inputs[0])
    safe = _vector(tree, frame, 'ADD', value, _vector(tree, frame, 'SCALE', (0, 0, 1), zero.outputs[0]))
    return _vector(tree, frame, 'NORMALIZE', safe)


def _normal_mixer(tree, base_color, detail_color, weight, output, location):
    frame = tree.nodes.new('NodeFrame')
    frame.label = "Texture Studio · Tangent Normal"
    frame.location = location

    def decode(color):
        scaled = _vector(tree, frame, 'SCALE', color, 2.0)
        return _unit(tree, frame, _vector(tree, frame, 'SUBTRACT', scaled, (1, 1, 1)))

    base = decode(base_color)
    detail = decode(detail_color)

    # RNM: normalize(t * dot(t, u) - u * t.z). The equivalent scaled form
    # avoids dividing by t.z. See Barré-Brisebois and Hill, Blending in Detail.
    t = _vector(tree, frame, 'ADD', base, (0, 0, 1))
    u = _vector(tree, frame, 'MULTIPLY', detail, (-1, -1, 1))
    xyz = tree.nodes.new('ShaderNodeSeparateXYZ')
    xyz.parent = frame
    xyz.location = (195, -1190)
    tree.links.new(t, xyz.inputs[0])
    rotated = _vector(tree, frame, 'SUBTRACT',
                      _vector(tree, frame, 'SCALE', t, _vector(tree, frame, 'DOT_PRODUCT', t, u)),
                      _vector(tree, frame, 'SCALE', u, xyz.outputs["Z"]))
    rnm = _unit(tree, frame, rotated)

    choice = tree.nodes.new('ShaderNodeMix')
    choice.data_type = 'VECTOR'
    choice.parent = frame
    choice.location = (390, -1200)
    choice[CHANNEL] = "Normal"
    choice[MODE] = 'MIX'
    slots = _enabled_inputs(choice)
    slots["Factor"].default_value = 0.0
    tree.links.new(detail, slots["A"])
    tree.links.new(rnm, slots["B"])

    mix = tree.nodes.new('ShaderNodeMix')
    mix.data_type = 'VECTOR'
    mix.parent = frame
    mix.location = (585, -1200)
    slots = _enabled_inputs(mix)
    tree.links.new(weight, slots["Factor"])
    tree.links.new(base, slots["A"])
    tree.links.new(next(socket for socket in choice.outputs if socket.enabled), slots["B"])
    normal = _unit(tree, frame, next(socket for socket in mix.outputs if socket.enabled))
    packed = _vector(tree, frame, 'ADD', _vector(tree, frame, 'SCALE', normal, 0.5), (0.5, 0.5, 0.5))
    tree.links.new(packed, output)
    del frame["layout_index"]


def prepare(tree, channels):
    """Upgrade a copy of the original fill interface, checking its native wiring."""
    output = next((node for node in tree.nodes if node.type == 'GROUP_OUTPUT' and node.is_active_output), None)
    recipes = []
    for name, _, maximum, _ in channels:
        socket = output.inputs.get(name) if output else None
        mix = socket.links[0].from_node if socket and socket.is_linked else None
        if (mix is None or mix.type != 'MIX' or mix.data_type != ('RGBA' if maximum is None else 'FLOAT')
                or mix.blend_type != 'MIX' or mix.mute
                or len(next(port for port in mix.outputs if port.enabled).links) != 1):
            raise ValueError("The original Fill shader changed. Preserve it or restore its native channel wiring.")
        inputs = _enabled_inputs(mix)
        a, b, factor = (inputs[key] for key in ("A", "B", "Factor"))
        if not all(port.is_linked for port in (a, b, factor)):
            raise ValueError("The original Fill channel inputs changed.")
        a, b, factor = (port.links[0].from_socket for port in (a, b, factor))
        if a.node.type != 'GROUP_INPUT' or b.node.type != 'GROUP_INPUT' or a.name != f"Under {name}" or b.name != name:
            raise ValueError("The original Fill channel inputs changed.")
        recipes.append((name, mix, socket, a, b, factor))

    for name, mix, output_socket, a, b, factor in recipes:
        if name == "Normal":
            _normal_mixer(tree, a, b, factor, output_socket, tuple(mix.location))
            tree.nodes.remove(mix)
        else:
            mix[CHANNEL] = name
            mix[MODE] = 'MIX'


def apply_mode(tree, channel, selected, maximum):
    mixer = _mixer(tree, channel)
    if mixer is None:
        raise ValueError("The Fill blend nodes changed.")
    if channel == "Normal":
        _enabled_inputs(mixer)["Factor"].default_value = float(selected == 'DETAIL')
    elif maximum is None:
        mixer.blend_type = selected
    else:
        inputs = _enabled_inputs(mixer)
        group_input = next((node for node in tree.nodes if node.type == 'GROUP_INPUT'
                            and node.outputs.get(channel)), None)
        if group_input is None or not inputs["A"].is_linked or not inputs["B"].is_linked:
            raise ValueError("The scalar blend inputs changed.")
        upper = group_input.outputs[channel]
        calculation = next((node for node in tree.nodes if node.get(SCALAR) == channel), None)
        clamp = next((node for node in tree.nodes if node.get(CLAMP) == channel), None)
        previous = inputs["B"].links[0].from_socket
        if previous != upper and (clamp is None or previous != clamp.outputs[0]):
            raise ValueError("The scalar blend input has an external connection.")
        if selected == 'MIX':
            tree.links.new(upper, inputs["B"])
        else:
            if calculation is None or clamp is None:
                if calculation is not None or clamp is not None:
                    raise ValueError("The scalar calculation changed.")
                calculation = tree.nodes.new('ShaderNodeMath')
                calculation[SCALAR] = channel
                calculation.location = (mixer.location.x - 410, mixer.location.y - 35)
                clamp = tree.nodes.new('ShaderNodeClamp')
                clamp[CLAMP] = channel
                clamp.location = (mixer.location.x - 205, mixer.location.y - 35)
                clamp.inputs["Min"].default_value = 0.0
                clamp.inputs["Max"].default_value = maximum
                tree.links.new(inputs["A"].links[0].from_socket, calculation.inputs[0])
                tree.links.new(upper, calculation.inputs[1])
                tree.links.new(calculation.outputs[0], clamp.inputs["Value"])
            calculation.operation = selected
            tree.links.new(clamp.outputs[0], inputs["B"])
    mixer[MODE] = selected
