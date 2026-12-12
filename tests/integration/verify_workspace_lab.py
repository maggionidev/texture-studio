"""Check that the optional Workspace shares the material and preserves editor layouts."""

import os
from pathlib import Path
import sys
import traceback

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_extension import install
from verify_workspace import capture, selection


def workflow(package, screenshots):
    screenshots.mkdir(parents=True, exist_ok=True)
    addon = install(package)
    window = bpy.context.window
    conventional = window.workspace
    scene = window.scene
    cube = bpy.context.object
    assert bpy.ops.texture_studio.create_material() == {'FINISHED'}
    material = cube.active_material
    assert bpy.ops.texture_studio.edit_layers(action='ADD') == {'FINISHED'}
    _, fill = selection(addon, material)
    fill.inputs["Base Color"].default_value = (0.055, 0.27, 0.32, 1)
    fill.inputs["Roughness"].default_value = 0.3
    assert bpy.ops.texture_studio.open_workspace() == {'FINISHED'}
    for _ in range(5):
        yield
    classic = window.workspace
    original_areas = {area.type for area in window.screen.areas}
    assert original_areas == {'VIEW_3D', 'PROPERTIES', 'FILE_BROWSER'}
    capture(window, screenshots / "01-classic.png")

    assert bpy.ops.texture_studio.open_workspace(experimental=True) == {'FINISHED'}
    for _ in range(5):
        yield
    lab = window.workspace
    assert addon.workspace.is_experimental(lab)
    assert window.scene == scene and bpy.context.object == cube
    assert {area.type for area in window.screen.areas} == original_areas | {'IMAGE_EDITOR'}
    viewport = next(area for area in window.screen.areas if area.type == 'VIEW_3D')
    image = next(area for area in window.screen.areas if area.type == 'IMAGE_EDITOR')
    inspector = next(area for area in window.screen.areas if area.type == 'PROPERTIES')
    assets = next(area for area in window.screen.areas if area.ui_type == 'ASSETS')
    assert viewport.width > image.width and viewport.x < image.x < inspector.x
    assert viewport.spaces.active.show_region_toolbar and not viewport.spaces.active.show_region_ui
    assert inspector.spaces.active.context == 'TOOL'
    region = next(region for region in viewport.regions if region.type == 'WINDOW')
    with bpy.context.temp_override(window=window, area=viewport, region=region):
        assert bpy.ops.view3d.view_selected(use_all_regions=False) == {'FINISHED'}
    viewport.spaces.active.region_3d.view_distance *= 1.6
    viewport.spaces.active.overlay.show_overlays = False
    for _ in range(4):
        yield
    capture(window, screenshots / "02-lab.png")
    with bpy.context.temp_override(window=window, area=viewport, region=region):
        assert bpy.ops.texture_studio.add_paint_layer(resolution='256') == {'FINISHED'}
        assert bpy.ops.texture_studio.paint_layer(action='IMAGE') == {'FINISHED'}
    _, layer = selection(addon, material)
    target = addon.layers.paint_target(layer, 'COLOR')
    assert image.spaces.active.mode == 'PAINT' and image.spaces.active.image == target.image
    assert assets.ui_type == 'ASSETS'
    for _ in range(5):
        yield
    capture(window, screenshots / "03-paint.png")
    drawn = []

    def observe_popup(panel, context):
        drawn.append(context.area.type)

    panel = addon.ui.TEXTURE_STUDIO_PT_layers
    panel.append(observe_popup)
    try:
        with bpy.context.temp_override(window=window, area=viewport, region=region):
            result = bpy.ops.wm.call_panel('INVOKE_DEFAULT', name="TEXTURE_STUDIO_PT_layers")
            assert 'CANCELLED' not in result, result
        for _ in range(3):
            yield
        assert 'VIEW_3D' in drawn, (result, drawn)
    finally:
        panel.remove(observe_popup)
    capture(window, screenshots / "04-layers-popover.png")
    window.event_simulate(type='ESC', value='PRESS')
    window.event_simulate(type='ESC', value='RELEASE')
    yield
    assets.spaces.active.params.filter_search = "Copper"

    window.workspace = conventional
    yield
    assert bpy.context.object.active_material == material
    assert selection(addon, material)[1][addon.layers.LAYER_ID] == layer[addon.layers.LAYER_ID]
    viewport = next(area for area in window.screen.areas if area.type == 'VIEW_3D')
    viewport.spaces.active.show_region_ui = True
    yield
    sidebar = next(region for region in viewport.regions if region.type == 'UI')
    sidebar.active_panel_category = "Texture Studio"
    for _ in range(3):
        yield
    assert bpy.ops.texture_studio.open_workspace() == {'FINISHED'}
    yield
    assert window.workspace == classic and {area.type for area in window.screen.areas} == original_areas
    assert bpy.ops.texture_studio.open_workspace(experimental=True) == {'FINISHED'}
    yield
    assert window.workspace == lab and assets.spaces.active.params.filter_search == "Copper"

    path = Path(os.environ["TMP"]) / "workspace-lab.blend"
    assert bpy.ops.wm.save_as_mainfile(filepath=str(path)) == {'FINISHED'}
    assert bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=True) == {'FINISHED'}
    yield
    assert addon.workspace.is_experimental(bpy.context.workspace)
    assert bpy.context.object.active_material.name == "Cube · Texture Studio"
    image = next(area.spaces.active for area in bpy.context.screen.areas if area.type == 'IMAGE_EDITOR')
    assert image.image and image.image.packed_file
    assert sum(addon.workspace.is_experimental(entry) for entry in bpy.data.workspaces) == 1
    print("WORKSPACE_LAB_LAYOUT_PAINT_REUSE_REOPEN_OK", flush=True)
    bpy.ops.wm.quit_blender()


if __name__ == "__main__":
    package, screenshots = map(Path, sys.argv[sys.argv.index("--") + 1:])
    steps = workflow(package, screenshots)

    def advance():
        try:
            next(steps)
        except StopIteration:
            return None
        except Exception:
            traceback.print_exc()
            sys.stderr.flush()
            os._exit(1)
        return 0.35

    bpy.app.timers.register(advance, first_interval=0.6, persistent=True)
