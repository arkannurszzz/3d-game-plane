"""
WW1 Low-Poly Terrain Generator for Blender
Run: blender --background --python blender_terrain.py
"""
import bpy
import bmesh
import math
import random
from mathutils import Vector, noise

random.seed(42)

# ============================================================
# CONFIG
# ============================================================
TERRAIN_SIZE = 1000
TERRAIN_SUBDIVS = 100
TERRAIN_Y_OFFSET = -15.0   # terrain down so plane at y=0 flies above
RUNWAY_CLEAR_RADIUS = 60    # flat area around origin
HEIGHT_MAX = 40.0
NOISE_SCALE = 0.008
NOISE_OCTAVES = 5
TREE_EXCLUSION = 120        # no trees within this from origin
TREE_COUNT = 800

# ============================================================
# CLEANUP
# ============================================================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for m in list(bpy.data.materials):
    bpy.data.materials.remove(m)
for mesh in list(bpy.data.meshes):
    bpy.data.meshes.remove(mesh)

# ============================================================
# HELPERS
# ============================================================
def hex_to_linear(hex_str):
    h = hex_str.lstrip('#')
    r, g, b = (int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    def to_lin(c):
        return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92
    return (to_lin(r), to_lin(g), to_lin(b))

def make_mat(name, color, alpha=1.0, metallic=0.0, roughness=0.8):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    return mat

def lerp_col(a, b, t):
    t = max(0, min(1, t))
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))

# ============================================================
# COLORS
# ============================================================
C_DEEP_GREEN  = hex_to_linear("2d5a27")
C_FOREST      = hex_to_linear("3a6b35")
C_GRASS       = hex_to_linear("5a8f4a")
C_LIGHT_GRASS = hex_to_linear("7aaa5a")
C_SAND        = hex_to_linear("c2b280")
C_DIRT        = hex_to_linear("8b7355")
C_ROCK        = hex_to_linear("7a7a6a")
C_SNOW        = hex_to_linear("e8e8e0")
C_WATER       = hex_to_linear("2a7ab5")
C_TRUNK       = hex_to_linear("5c4033")
C_LEAF_DARK   = hex_to_linear("2d5a27")
C_LEAF_MID    = hex_to_linear("3a7a30")
C_LEAF_LIGHT  = hex_to_linear("4a9a3a")
C_CLOUD       = hex_to_linear("eaeaea")
C_HANGAR      = hex_to_linear("6b5b4a")
C_RUNWAY      = hex_to_linear("8b7355")

# ============================================================
# 1. TERRAIN with multi-octave noise
# ============================================================
print(">> Creating terrain...")
bpy.ops.mesh.primitive_plane_add(size=TERRAIN_SIZE, location=(0, 0, 0))
terrain = bpy.context.active_object
terrain.name = "Terrain"

bpy.ops.object.mode_set(mode='EDIT')
bm = bmesh.from_edit_mesh(terrain.data)
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=TERRAIN_SUBDIVS - 1, use_grid_fill=True)
bmesh.update_edit_mesh(terrain.data)
bpy.ops.object.mode_set(mode='OBJECT')

print(">> Sculpting terrain heights...")
def get_raw_height(x, y):
    """Calculate terrain height at x,y (before offset)."""
    n = 0.0
    amp = 1.0
    freq = NOISE_SCALE
    for _ in range(NOISE_OCTAVES):
        n += amp * noise.noise(Vector((x * freq + 7.3, y * freq + 2.8, 0)))
        amp *= 0.45
        freq *= 2.1
    height = n * HEIGHT_MAX

    # River valleys
    river1 = math.sin(x * 0.004 + 0.5) * math.cos(y * 0.006)
    river2 = math.cos(x * 0.003 - 1.2) * math.sin(y * 0.005 + 0.8)
    river = max(river1, river2)
    if river > 0.6:
        height -= (river - 0.6) * 30

    # Mountain ridges in the distance
    dist_center = math.sqrt(x * x + y * y)
    if dist_center > 200:
        ridge = noise.noise(Vector((x * 0.003, y * 0.003, 5.0)))
        if ridge > 0.2:
            height += (ridge - 0.2) * 40 * min((dist_center - 200) / 200, 1.0)

    # Flatten spawn area
    if dist_center < RUNWAY_CLEAR_RADIUS:
        t = (dist_center / RUNWAY_CLEAR_RADIUS) ** 2
        height = height * t

    # Edge falloff
    half = TERRAIN_SIZE / 2
    dist_edge = min(half - abs(x), half - abs(y))
    if dist_edge < 60:
        height *= max(dist_edge / 60, 0)

    return height

for v in terrain.data.vertices:
    h = get_raw_height(v.co.x, v.co.y)
    v.co.z = h + TERRAIN_Y_OFFSET

# Decimate
print(">> Decimating for low-poly look...")
dec = terrain.modifiers.new(name="Decimate", type='DECIMATE')
dec.ratio = 0.25
bpy.ops.object.modifier_apply(modifier="Decimate")
bpy.ops.object.shade_flat()

# ============================================================
# 2. VERTEX COLORS
# ============================================================
print(">> Painting terrain colors...")
mesh = terrain.data
if not mesh.vertex_colors:
    mesh.vertex_colors.new(name="Col")
vcol = mesh.vertex_colors["Col"]

def height_to_color(z):
    h = z - TERRAIN_Y_OFFSET  # original height
    if h < -3:
        return (*C_SAND, 1.0)          # underwater sand
    elif h < 0:
        return (*lerp_col(C_SAND, C_DIRT, (h + 3) / 3), 1.0)  # beach
    elif h < 5:
        return (*lerp_col(C_GRASS, C_LIGHT_GRASS, h / 5), 1.0)
    elif h < 12:
        return (*lerp_col(C_LIGHT_GRASS, C_FOREST, (h - 5) / 7), 1.0)
    elif h < 20:
        return (*lerp_col(C_FOREST, C_DEEP_GREEN, (h - 12) / 8), 1.0)
    elif h < 30:
        return (*lerp_col(C_ROCK, C_ROCK, (h - 20) / 10), 1.0)
    elif h < 38:
        return (*lerp_col(C_ROCK, C_SNOW, (h - 30) / 8), 1.0)
    else:
        return (*C_SNOW, 1.0)

for poly in mesh.polygons:
    for li in poly.loop_indices:
        vi = mesh.loops[li].vertex_index
        vcol.data[li].color = height_to_color(mesh.vertices[vi].co.z)

# Terrain material with vertex colors
mat_t = bpy.data.materials.new(name="TerrainMat")
mat_t.use_nodes = True
nodes = mat_t.node_tree.nodes
links = mat_t.node_tree.links
bsdf = nodes["Principled BSDF"]
bsdf.inputs["Roughness"].default_value = 0.85
vc = nodes.new(type='ShaderNodeVertexColor')
vc.layer_name = "Col"
links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
terrain.data.materials.append(mat_t)

# ============================================================
# 3. WATER
# ============================================================
print(">> Creating water...")
bpy.ops.mesh.primitive_plane_add(size=TERRAIN_SIZE, location=(0, 0, TERRAIN_Y_OFFSET - 2))
water = bpy.context.active_object
water.name = "Water"
water.data.materials.append(make_mat("WaterMat", C_WATER, alpha=0.75, metallic=0.3, roughness=0.15))

# ============================================================
# 4. TREES — raycast onto terrain surface
# ============================================================
print(">> Planting trees...")

# Build depsgraph for raycasting
depsgraph = bpy.context.evaluated_depsgraph_get()
terrain_eval = terrain.evaluated_get(depsgraph)

def raycast_terrain_z(x, y):
    """Cast ray downward to find terrain surface z at (x,y)."""
    origin = Vector((x, y, 100))
    direction = Vector((0, 0, -1))
    result, loc, normal, index = terrain_eval.ray_cast(origin, direction)
    if result:
        return loc.z
    return None

# Tree template — properly sized for the plane
def make_tree():
    objs = []

    # Trunk
    bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=0.35, location=(0, 0, 0.175))
    trunk = bpy.context.active_object
    trunk.name = "TT"
    trunk.data.materials.append(make_mat("Trunk", C_TRUNK, roughness=0.9))
    objs.append(trunk)

    # 3 leaf cones (bottom to top, larger to smaller)
    leaf_colors = [C_LEAF_DARK, C_LEAF_MID, C_LEAF_LIGHT]
    for i, (z, r, h, col) in enumerate([
        (0.4, 0.22, 0.35, leaf_colors[0]),
        (0.55, 0.17, 0.3, leaf_colors[1]),
        (0.68, 0.12, 0.22, leaf_colors[2]),
    ]):
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r, depth=h, location=(0, 0, z))
        cone = bpy.context.active_object
        cone.name = f"TL{i}"
        cone.data.materials.append(make_mat(f"Leaf{i}", col, roughness=0.9))
        objs.append(cone)

    # Join
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    bpy.ops.object.shade_flat()
    tree = bpy.context.active_object
    tree.name = "TreeTemplate"
    return tree

tree_tmpl = make_tree()

trees_col = bpy.data.collections.new("Trees")
bpy.context.scene.collection.children.link(trees_col)

placed = 0
attempts = 0
max_attempts = TREE_COUNT * 10

while placed < TREE_COUNT and attempts < max_attempts:
    attempts += 1
    x = random.uniform(-450, 450)
    y = random.uniform(-450, 450)
    dist = math.sqrt(x * x + y * y)

    # Skip spawn area
    if dist < TREE_EXCLUSION:
        continue

    # Raycast to find exact terrain surface
    z = raycast_terrain_z(x, y)
    if z is None:
        continue

    # Only place on grassy/forest areas (original height 1-18)
    orig_h = z - TERRAIN_Y_OFFSET
    if orig_h < 1 or orig_h > 18:
        continue

    tc = tree_tmpl.copy()
    tc.data = tree_tmpl.data
    tc.name = f"Tree_{placed:03d}"
    tc.location = (x, y, z)
    s = random.uniform(0.7, 1.8)
    tc.scale = (s, s, s)
    tc.rotation_euler.z = random.uniform(0, math.pi * 2)
    trees_col.objects.link(tc)
    placed += 1

print(f"   Placed {placed} trees")

# Hide template
try:
    bpy.context.scene.collection.objects.unlink(tree_tmpl)
except RuntimeError:
    pass
if tree_tmpl.name not in trees_col.objects:
    trees_col.objects.link(tree_tmpl)
tree_tmpl.hide_set(True)
tree_tmpl.hide_render = True

# ============================================================
# 5. CLOUDS — smaller, more natural
# ============================================================
print(">> Creating clouds...")
mat_cloud = make_mat("CloudMat", C_CLOUD, alpha=0.85, roughness=1.0)

clouds_col = bpy.data.collections.new("Clouds")
bpy.context.scene.collection.children.link(clouds_col)

for i in range(20):
    cx = random.uniform(-400, 400)
    cy = random.uniform(-400, 400)
    cz = random.uniform(30, 55)

    parts = []
    n_parts = random.randint(3, 5)
    for j in range(n_parts):
        ox = random.uniform(-3, 3)
        oy = random.uniform(-3, 3)
        oz = random.uniform(-1, 1)
        r = random.uniform(1.5, 3.5)
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=6, ring_count=4,
            radius=r, location=(cx + ox, cy + oy, cz + oz)
        )
        sp = bpy.context.active_object
        sp.data.materials.append(mat_cloud)
        bpy.ops.object.shade_flat()
        parts.append(sp)

    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    cloud = bpy.context.active_object
    cloud.name = f"Cloud_{i:02d}"
    try:
        bpy.context.scene.collection.objects.unlink(cloud)
    except RuntimeError:
        pass
    if cloud.name not in clouds_col.objects:
        clouds_col.objects.link(cloud)

# ============================================================
# 6. AIRFIELD at origin
# ============================================================
print(">> Building airfield...")
flat_z = TERRAIN_Y_OFFSET

bldg_col = bpy.data.collections.new("Airfield")
bpy.context.scene.collection.children.link(bldg_col)

mat_hng = make_mat("HangarMat", C_HANGAR, roughness=0.9)
mat_rwy = make_mat("RunwayMat", C_RUNWAY, roughness=0.95)

# Runway — long along Blender Y axis (becomes Three.js Z = plane forward)
rwy_z = raycast_terrain_z(0, 0)
if rwy_z is None:
    rwy_z = flat_z
print(f"   Runway terrain height: {rwy_z:.2f}")
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, rwy_z + 0.08))
rwy = bpy.context.active_object
rwy.name = "Runway"
rwy.scale = (4, 50, 1)  # 8 wide (X), 100 long (Y→Z in Three.js)
rwy.data.materials.append(mat_rwy)

# Add runway markings via a slightly lighter center stripe
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, rwy_z + 0.12))
stripe = bpy.context.active_object
stripe.name = "RunwayStripe"
stripe.scale = (0.3, 48, 1)
stripe.data.materials.append(make_mat("StripeMat", hex_to_linear("a08960"), roughness=0.95))
bpy.ops.object.shade_flat()

# Side edge markings
for side_x in [-3.5, 3.5]:
    bpy.ops.mesh.primitive_plane_add(size=1, location=(side_x, 0, rwy_z + 0.11))
    edge = bpy.context.active_object
    edge.name = f"RunwayEdge_{side_x}"
    edge.scale = (0.15, 48, 1)
    edge.data.materials.append(make_mat(f"EdgeMat_{side_x}", hex_to_linear("d4c49a"), roughness=0.95))

# Collect all runway parts
for obj_name in ["Runway", "RunwayStripe", "RunwayEdge_-3.5", "RunwayEdge_3.5"]:
    obj = bpy.data.objects.get(obj_name)
    if obj:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.ops.object.shade_flat()
        try:
            bpy.context.scene.collection.objects.unlink(obj)
        except RuntimeError:
            pass
        if obj.name not in bldg_col.objects:
            bldg_col.objects.link(obj)

# Hangars — off to the side of runway, raycast to terrain
for hi, oy in enumerate([-8, 0, 8]):
    hx, hy = -8, oy

    # Raycast to find terrain height at hangar position
    hz = raycast_terrain_z(hx, hy)
    if hz is None:
        hz = flat_z

    bpy.ops.mesh.primitive_cube_add(size=1, location=(hx, hy, hz + 0.75))
    base = bpy.context.active_object
    base.name = f"H{hi}_b"
    base.scale = (2, 1.5, 0.75)
    base.data.materials.append(mat_hng)

    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.5, depth=2.5,
                                     location=(hx, hy, hz + 2))
    roof = bpy.context.active_object
    roof.name = f"H{hi}_r"
    roof.rotation_euler = (math.pi / 2, 0, 0)
    roof.scale = (1, 0.4, 1)
    roof.data.materials.append(mat_hng)

    bpy.ops.object.select_all(action='DESELECT')
    base.select_set(True)
    roof.select_set(True)
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.join()
    bpy.ops.object.shade_flat()
    hng = bpy.context.active_object
    hng.name = f"Hangar_{hi}"
    try:
        bpy.context.scene.collection.objects.unlink(hng)
    except RuntimeError:
        pass
    if hng.name not in bldg_col.objects:
        bldg_col.objects.link(hng)

# ============================================================
# 7. LIGHTING
# ============================================================
print(">> Lighting...")
bpy.ops.object.light_add(type='SUN', location=(100, 100, 100))
sun = bpy.context.active_object
sun.name = "Sun"
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(50), math.radians(15), math.radians(30))

# ============================================================
# 8. EXPORT
# ============================================================
export_path = r"c:\halo\arkan\ww1-plane-3d\public\models\terrain.glb"
blend_path = r"c:\halo\arkan\ww1-plane-3d\terrain.blend"
print(f">> Exporting GLB...")

bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(
    filepath=export_path,
    export_format='GLB',
    use_selection=False,
    export_apply=True,
    export_materials='EXPORT',
)
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

print("=" * 50)
print("DONE!")
print(f"  GLB:   {export_path}")
print(f"  Blend: {blend_path}")
print("=" * 50)
