"""Validate 06B2 with native shaders and a packed Cycles Base Color proof."""

import os
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_blends import diagnostic
from verify_extension import install
from verify_layer_groups import create_group_scene
from verify_procedurals import difference, selected


def snapshot(scene, context):
    return (
        {item.name for item in bpy.data.scenes},
        {item.name for item in bpy.data.objects},
        {item.name for item in bpy.data.meshes},
        {item.name for item in bpy.data.materials},
        scene.render.engine,
        context.scene,
        context.object,
        tuple(context.selected_objects),
    )


def variation(samples):
    return max(color[0] for color in samples) - min(color[0] for color in samples)


def run(package, scratch):
    previous = package.with_name("texture_studio-0.7.2.zip")
    addon = install(previous if previous.is_file() else package)
    context = bpy.context
    scene, cube, plane = create_group_scene()
    scene.render.image_settings.file_format = 'OPEN_EXR'
    scene.render.image_settings.color_depth = '32'
    material = addon.materials.create_material(plane)
    context.view_layer.objects.active = plane
    assert bpy.ops.texture_studio.edit_layers(action='ADD') == {'FINISHED'}
    edit = bpy.ops.texture_studio.edit_procedural
    assert edit(action='PATTERN', pattern='GRADIENT') == {'FINISHED'}
    assert edit(action='SECOND_PATTERN', pattern='NOISE') == {'FINISHED'}
    assert edit(action='COMBINE', combination='MIX') == {'FINISHED'}
    stack, layer, source = selected(addon, material)
    key = layer[addon.layers.LAYER_ID]
    tree = source.node_tree
    addon.procedural.mix_inputs(tree)["Factor"].default_value = 0.2
    tree.nodes["Mapping"].inputs["Scale"].default_value = (0.5, 0.5, 0.5)
    tree.nodes["Mapping"].inputs["Location"].default_value = (0.5, 0.5, 0.5)

    if previous.is_file():
        file = scratch / "from-0.7.2.blend"
        assert bpy.ops.wm.save_as_mainfile(filepath=str(file)) == {'FINISHED'}
        addon = install(package)
        assert bpy.ops.wm.open_mainfile(filepath=str(file)) == {'FINISHED'}
        scene = bpy.context.scene
        cube, plane = scene.objects["Cube"], scene.objects["Plane"]
        material = plane.active_material
        stack, layer, source = selected(addon, material)
        tree = source.node_tree
        assert layer[addon.layers.LAYER_ID] == key
        assert tree.nodes[addon.procedural.SECOND_PATTERN]["pattern"] == 'NOISE'
        assert abs(addon.procedural.mix_inputs(tree)["Factor"].default_value - 0.2) < 0.001
        print("TRIPLANAR_UPGRADE_0_7_2_OK", flush=True)

    graph = material.node_tree
    surface = next(node for node in graph.nodes if node.type == 'OUTPUT_MATERIAL').inputs["Surface"]

    def render(output=None):
        return diagnostic(scene, graph, surface, output if output is not None else stack.outputs["Base Color"],
                          scratch, columns=(9, 12, 16, 19, 22))

    def camera_at(point):
        scene.camera.location = point
        scene.camera.rotation_euler = (-Vector(point)).to_track_quat('-Z', 'Y').to_euler()

    api = addon.procedural
    amount = api.mix_inputs(tree)["Factor"]
    amount.default_value = 0
    assert edit(action='PROJECTION', projection='Object') == {'FINISHED'}
    plane.hide_render = True
    cube.hide_render = False
    cube.data.materials.clear()
    cube.data.materials.append(material)
    camera_at((5, 0, 0))
    flat_side = render()
    camera_at((0, 0, 5))
    flat_top = render()
    assert variation(flat_side) < 0.015 and variation(flat_top) > 0.3
    assert edit(action='PROJECTION', projection='Triplanar') == {'FINISHED'}
    assert api.projection(tree) == "Triplanar"
    assert difference(render(), flat_top) < 0.02
    for axis in ((5, 0, 0), (0, 5, 0), (0, 0, 5)):
        camera_at(axis)
        assert variation(render()) > 0.3, axis

    second = tree.nodes[api.SECOND_PATTERN]
    samplers = [second.node_tree.nodes[name].node_tree for name in api.triplanar.SAMPLERS]
    assert len(set(samplers)) == 1
    external = samplers[0].nodes.new('ShaderNodeValue')
    assert edit(action='PROJECTION', projection='UV') == {'CANCELLED'}
    assert samplers[0].nodes.get(external.name) == external
    samplers[0].nodes.remove(external)
    inputs = api.triplanar.native(second).inputs
    assert inputs["Scale"].default_value == 5
    links = {link.as_pointer() for link in tree.links}
    inputs["Scale"].default_value = 7
    assert {link.as_pointer() for link in tree.links} == links
    assert edit(action='PROJECTION', projection='UV') == {'FINISHED'}
    assert tree.nodes[api.SECOND_PATTERN].inputs["Scale"].default_value == 7
    assert edit(action='PROJECTION', projection='Triplanar') == {'FINISHED'}
    for pattern in api.PATTERNS:
        assert edit(action='SECOND_PATTERN', pattern=pattern) == {'FINISHED'}
        assert api.triplanar.native(tree.nodes[api.SECOND_PATTERN]).bl_idname == api.PATTERNS[pattern][1]
    assert edit(action='SECOND_PATTERN', pattern='NOISE') == {'FINISHED'}
    addon.layers.edit(material, 'DUPLICATE')
    _, _, cloned = selected(addon, material)
    native = api.triplanar.native(cloned.node_tree.nodes[api.SECOND_PATTERN])
    native.inputs["Scale"].default_value = 20
    assert api.triplanar.native(tree.nodes[api.SECOND_PATTERN]).inputs["Scale"].default_value == 5
    addon.layers.edit(material, 'REMOVE')
    print("TRIPLANAR_AXIS_SAMPLING_COPY_AND_EDITS_OK", flush=True)

    # Bake the same triplanar material on the plane with its non-overlapping UV map.
    cube.hide_render = True
    plane.hide_render = False
    camera_at((0, 0, 5))
    amount.default_value = 0.25
    before = snapshot(scene, bpy.context)
    expected = render()
    links = {link.as_pointer() for link in graph.links}
    assert bpy.ops.texture_studio.bake_proof(resolution='128') == {'FINISHED'}
    assert snapshot(scene, bpy.context) == before
    assert {link.as_pointer() for link in graph.links} == links
    image = material[addon.bake_proof.LAST_PROOF]
    assert image.packed_file and tuple(image.size) == (128, 128)
    assert variance_across(image) > 0.15
    image_node = graph.nodes.new('ShaderNodeTexImage')
    image_node.image = image
    assert difference(render(image_node.outputs["Color"]), expected) < 0.04
    graph.nodes.remove(image_node)
    file = scratch / "baked-proof.blend"
    assert bpy.ops.wm.save_as_mainfile(filepath=str(file)) == {'FINISHED'}
    assert bpy.ops.wm.open_mainfile(filepath=str(file)) == {'FINISHED'}
    plane = bpy.context.scene.objects["Plane"]
    material = plane.active_material
    image = material[addon.bake_proof.LAST_PROOF]
    assert image.packed_file and variance_across(image) > 0.15
    assert api.projection(selected(addon, material)[2].node_tree) == "Triplanar"

    for uv in tuple(plane.data.uv_layers):
        plane.data.uv_layers.remove(uv)
    assert not plane.data.uv_layers
    before = snapshot(bpy.context.scene, bpy.context)
    assert bpy.ops.texture_studio.bake_proof(resolution='64') == {'CANCELLED'}
    assert snapshot(bpy.context.scene, bpy.context) == before
    assert material[addon.bake_proof.LAST_PROOF] == image
    print("BAKE_PROOF_COLOR_MATCH_PACK_REOPEN_AND_RESTORE_OK", flush=True)


def variance_across(image):
    width, height = image.size
    start = 4 * width * (height // 2)
    row = image.pixels[start:start + 4 * width:4]
    return max(row) - min(row)


if __name__ == "__main__":
    run(Path(sys.argv[sys.argv.index("--") + 1]), Path(os.environ["TMP"]))
