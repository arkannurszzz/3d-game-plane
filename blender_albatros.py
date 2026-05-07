"""
Albatros D.III WW1 Biplane Generator for Blender
Low-poly stylized model with flat shading.
Run: blender --background --python blender_albatros.py
"""
import bpy
import bmesh
import math
from mathutils import Vector

# ============================================================
# CONFIG
# ============================================================
SCALE = 1.5  # total length ~1.5 units to match Nieuport scale

# Export paths
GLB_PATH = r"c:\halo\arkan\ww1-plane-3d\public\models\albatros_d3.glb"
BLEND_PATH = r"c:\halo\arkan\ww1-plane-3d\models_src\albatros_d3.blend"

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
def hex_to_linear(hex_int):
    """Convert 0xRRGGBB int to linear RGB tuple."""
    r = ((hex_int >> 16) & 0xFF) / 255.0
    g = ((hex_int >> 8) & 0xFF) / 255.0
    b = (hex_int & 0xFF) / 255.0
    def to_lin(c):
        return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92
    return (to_lin(r), to_lin(g), to_lin(b))


def make_mat(name, hex_color, metallic=0.0, roughness=0.8):
    """Create a simple Principled BSDF material."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    col = hex_to_linear(hex_color)
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def set_flat_shading(obj):
    """Set flat shading on all polygons."""
    for poly in obj.data.polygons:
        poly.use_smooth = False


def assign_material(obj, mat):
    """Assign material to entire object."""
    obj.data.materials.append(mat)


def create_cylinder(name, vertices, radius, depth, location, rotation=(0, 0, 0)):
    """Create a cylinder mesh object."""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=depth,
        location=location,
        rotation=rotation,
    )
    obj = bpy.context.active_object
    obj.name = name
    set_flat_shading(obj)
    return obj


def create_cone(name, vertices, radius1, radius2, depth, location, rotation=(0, 0, 0)):
    """Create a cone mesh object."""
    bpy.ops.mesh.primitive_cone_add(
        vertices=vertices,
        radius1=radius1,
        radius2=radius2,
        depth=depth,
        location=location,
        rotation=rotation,
    )
    obj = bpy.context.active_object
    obj.name = name
    set_flat_shading(obj)
    return obj


def create_cube(name, size, location, scale=(1, 1, 1)):
    """Create a cube mesh object."""
    bpy.ops.mesh.primitive_cube_add(size=size, location=location, scale=scale)
    obj = bpy.context.active_object
    obj.name = name
    set_flat_shading(obj)
    return obj


def create_sphere(name, segments, ring_count, radius, location):
    """Create a UV sphere."""
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segments,
        ring_count=ring_count,
        radius=radius,
        location=location,
    )
    obj = bpy.context.active_object
    obj.name = name
    set_flat_shading(obj)
    return obj


# ============================================================
# MATERIALS
# ============================================================
mat_fuselage_upper = make_mat("FuselageUpper", 0xA07840, roughness=0.7)
mat_fuselage_lower = make_mat("FuselageLower", 0x6B7A45, roughness=0.7)
mat_upper_wing = make_mat("UpperWing", 0x7A6B40, roughness=0.9)
mat_lower_wing = make_mat("LowerWing", 0x5A6B35, roughness=0.9)
mat_engine = make_mat("Engine", 0x444444, metallic=0.6, roughness=0.4)
mat_propeller = make_mat("Propeller", 0x8B6914, roughness=0.6)
mat_wheels = make_mat("Wheels", 0x555555, metallic=0.3, roughness=0.6)
mat_struts = make_mat("Struts", 0xAAAAAA, metallic=0.5, roughness=0.4)
mat_tail_black = make_mat("TailBlack", 0x222222)
mat_tail_white = make_mat("TailWhite", 0xEEEEEE)
mat_tail_tan = make_mat("TailTan", 0xA07840, roughness=0.7)
mat_cross = make_mat("IronCross", 0x1A1A1A)  # dark patch for Eisernes Kreuz

S = SCALE  # shorthand

# ============================================================
# FUSELAGE - streamlined semi-monocoque shape
# Built from a cylinder tapered at both ends
# ============================================================
# Main fuselage body - elongated cylinder
fuse_len = 0.85 * S
fuse_radius = 0.065 * S

# Main body cylinder (8-sided for low-poly)
fuselage_upper = create_cylinder(
    "FuselageUpper", 8, fuse_radius, fuse_len,
    location=(0, 0, 0),
    rotation=(math.radians(90), 0, 0),
)
# Scale slightly oval
fuselage_upper.scale[2] = 0.85
bpy.ops.object.transform_apply(scale=True)

# Taper the fuselage using edit mode
bm = bmesh.new()
bm.from_mesh(fuselage_upper.data)
bm.verts.ensure_lookup_table()
for v in bm.verts:
    y = v.co.y
    # Taper toward rear (positive Y is front in construction, we'll orient later)
    t = (y + fuse_len / 2) / fuse_len  # 0=rear, 1=front
    if t < 0.3:
        # Rear taper
        taper = 0.4 + (t / 0.3) * 0.6
    elif t > 0.85:
        # Front slight taper
        taper = 1.0 - (t - 0.85) / 0.15 * 0.3
    else:
        taper = 1.0
    v.co.x *= taper
    v.co.z *= taper
bm.to_mesh(fuselage_upper.data)
bm.free()

assign_material(fuselage_upper, mat_fuselage_upper)

# Lower fuselage half - color split using a duplicate scaled down
fuselage_lower = create_cylinder(
    "FuselageLower", 8, fuse_radius * 0.98, fuse_len * 0.96,
    location=(0, 0, -0.005 * S),
    rotation=(math.radians(90), 0, 0),
)
fuselage_lower.scale[2] = 0.7
bpy.ops.object.transform_apply(scale=True)

# Apply same taper
bm = bmesh.new()
bm.from_mesh(fuselage_lower.data)
bm.verts.ensure_lookup_table()
for v in bm.verts:
    y = v.co.y
    t = (y + fuse_len * 0.96 / 2) / (fuse_len * 0.96)
    if t < 0.3:
        taper = 0.4 + (t / 0.3) * 0.6
    elif t > 0.85:
        taper = 1.0 - (t - 0.85) / 0.15 * 0.3
    else:
        taper = 1.0
    v.co.x *= taper
    v.co.z *= taper
    # Only keep bottom half vertices visible
    if v.co.z > 0.002 * S:
        v.co.z = 0.002 * S
bm.to_mesh(fuselage_lower.data)
bm.free()

assign_material(fuselage_lower, mat_fuselage_lower)

# ============================================================
# ENGINE / NOSE - pointed spinner
# ============================================================
nose_y = fuse_len / 2 + 0.02 * S

# Engine cowling
engine_cowl = create_cylinder(
    "EngineCowl", 8, fuse_radius * 0.95, 0.12 * S,
    location=(0, nose_y, 0),
    rotation=(math.radians(90), 0, 0),
)
engine_cowl.scale[2] = 0.85
bpy.ops.object.transform_apply(scale=True)
assign_material(engine_cowl, mat_engine)

# Pointed spinner cone
spinner = create_cone(
    "Spinner", 8, fuse_radius * 0.5, 0.0, 0.08 * S,
    location=(0, nose_y + 0.1 * S, 0),
    rotation=(math.radians(-90), 0, 0),
)
assign_material(spinner, mat_engine)

# Cylinder exhaust stubs (inline 6 detail)
for i in range(3):
    ey = nose_y - 0.02 * S + i * 0.03 * S
    for side in [-1, 1]:
        exh = create_cylinder(
            f"Exhaust_{i}_{side}", 6, 0.005 * S, 0.015 * S,
            location=(side * fuse_radius * 0.7, ey, 0.03 * S),
            rotation=(0, 0, 0),
        )
        assign_material(exh, mat_engine)

# ============================================================
# PROPELLER - 2 flat blades
# ============================================================
prop_y = nose_y + 0.14 * S
prop_hub = create_cylinder(
    "PropHub", 8, 0.015 * S, 0.02 * S,
    location=(0, prop_y, 0),
    rotation=(math.radians(90), 0, 0),
)
assign_material(prop_hub, mat_engine)

blade_len = 0.22 * S
blade_width = 0.03 * S
blade_thick = 0.005 * S

for i, angle in enumerate([0, math.pi]):
    blade = create_cube(
        f"PropBlade_{i}", 1.0,
        location=(math.cos(angle) * blade_len / 2, prop_y, math.sin(angle) * blade_len / 2),
        scale=(blade_len / 2, blade_thick / 2, blade_width / 2),
    )
    blade.rotation_euler[1] = angle + math.radians(15)
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    assign_material(blade, mat_propeller)

# ============================================================
# UPPER WING - wider (sesquiplane)
# ============================================================
upper_wing_span = 0.75 * S
upper_wing_chord = 0.14 * S
upper_wing_thick = 0.012 * S
upper_wing_y_pos = 0.05 * S  # slightly forward of center
upper_wing_z_pos = 0.12 * S  # above fuselage

upper_wing = create_cube(
    "UpperWing", 1.0,
    location=(0, upper_wing_y_pos, upper_wing_z_pos),
    scale=(upper_wing_span / 2, upper_wing_chord / 2, upper_wing_thick / 2),
)
bpy.ops.object.transform_apply(scale=True)
assign_material(upper_wing, mat_upper_wing)

# Iron Cross patches on upper wing (dark patches on top surface)
cross_size = 0.04 * S
for side in [-1, 1]:
    cross_x = side * upper_wing_span * 0.32
    # Horizontal bar
    cr_h = create_cube(
        f"CrossH_upper_{side}", 1.0,
        location=(cross_x, upper_wing_y_pos, upper_wing_z_pos + upper_wing_thick / 2 + 0.001 * S),
        scale=(cross_size / 2, cross_size * 0.3 / 2, 0.001 * S),
    )
    bpy.ops.object.transform_apply(scale=True)
    assign_material(cr_h, mat_cross)
    # Vertical bar
    cr_v = create_cube(
        f"CrossV_upper_{side}", 1.0,
        location=(cross_x, upper_wing_y_pos, upper_wing_z_pos + upper_wing_thick / 2 + 0.001 * S),
        scale=(cross_size * 0.3 / 2, cross_size / 2, 0.001 * S),
    )
    bpy.ops.object.transform_apply(scale=True)
    assign_material(cr_v, mat_cross)

# ============================================================
# LOWER WING - narrower (sesquiplane characteristic)
# ============================================================
lower_wing_span = 0.55 * S  # narrower than upper
lower_wing_chord = 0.11 * S
lower_wing_thick = 0.01 * S
lower_wing_y_pos = 0.05 * S
lower_wing_z_pos = -0.04 * S  # below fuselage

lower_wing = create_cube(
    "LowerWing", 1.0,
    location=(0, lower_wing_y_pos, lower_wing_z_pos),
    scale=(lower_wing_span / 2, lower_wing_chord / 2, lower_wing_thick / 2),
)
bpy.ops.object.transform_apply(scale=True)
assign_material(lower_wing, mat_lower_wing)

# Iron Cross patches on lower wing
for side in [-1, 1]:
    cross_x = side * lower_wing_span * 0.35
    cr_h = create_cube(
        f"CrossH_lower_{side}", 1.0,
        location=(cross_x, lower_wing_y_pos, lower_wing_z_pos - lower_wing_thick / 2 - 0.001 * S),
        scale=(cross_size * 0.8 / 2, cross_size * 0.25 / 2, 0.001 * S),
    )
    bpy.ops.object.transform_apply(scale=True)
    assign_material(cr_h, mat_cross)
    cr_v = create_cube(
        f"CrossV_lower_{side}", 1.0,
        location=(cross_x, lower_wing_y_pos, lower_wing_z_pos - lower_wing_thick / 2 - 0.001 * S),
        scale=(cross_size * 0.25 / 2, cross_size * 0.8 / 2, 0.001 * S),
    )
    bpy.ops.object.transform_apply(scale=True)
    assign_material(cr_v, mat_cross)

# ============================================================
# V-SHAPED INTERPLANE STRUTS
# ============================================================
strut_thickness = 0.006 * S

for side in [-1, 1]:
    # V-strut positions along span
    for frac in [0.3, 0.65]:
        upper_x = side * upper_wing_span * frac / 2
        lower_x = side * lower_wing_span * frac / 2
        # Middle convergence point (V shape)
        mid_x = (upper_x + lower_x) / 2
        mid_z = (upper_wing_z_pos + lower_wing_z_pos) / 2 - 0.01 * S

        # Upper half of V
        dx = upper_x - mid_x
        dz = upper_wing_z_pos - mid_z
        length_upper = math.sqrt(dx ** 2 + dz ** 2)
        angle_upper = math.atan2(dx, dz)

        strut_u = create_cylinder(
            f"VStrutU_{side}_{frac}", 4, strut_thickness, length_upper,
            location=((upper_x + mid_x) / 2, upper_wing_y_pos, (upper_wing_z_pos + mid_z) / 2),
            rotation=(0, angle_upper, 0),
        )
        assign_material(strut_u, mat_struts)

        # Lower half of V
        dx2 = lower_x - mid_x
        dz2 = lower_wing_z_pos - mid_z
        length_lower = math.sqrt(dx2 ** 2 + dz2 ** 2)
        angle_lower = math.atan2(dx2, dz2)

        strut_l = create_cylinder(
            f"VStrutL_{side}_{frac}", 4, strut_thickness, length_lower,
            location=((lower_x + mid_x) / 2, lower_wing_y_pos, (lower_wing_z_pos + mid_z) / 2),
            rotation=(0, angle_lower, 0),
        )
        assign_material(strut_l, mat_struts)

# Center cabane struts (connecting upper wing to fuselage)
for side in [-1, 1]:
    for yoff in [-0.03 * S, 0.03 * S]:
        cab_x_top = side * 0.04 * S
        cab_x_bot = side * 0.02 * S
        dx = cab_x_top - cab_x_bot
        dz = upper_wing_z_pos - 0.04 * S
        cab_len = math.sqrt(dx ** 2 + dz ** 2)
        cab_angle = math.atan2(dx, dz)

        cab = create_cylinder(
            f"CabaneStrut_{side}_{yoff:.3f}", 4, strut_thickness * 0.8, cab_len,
            location=((cab_x_top + cab_x_bot) / 2, upper_wing_y_pos + yoff, (upper_wing_z_pos + 0.04 * S) / 2),
            rotation=(0, cab_angle, 0),
        )
        assign_material(cab, mat_struts)

# ============================================================
# LANDING GEAR - V-struts + 2 wheels + axle
# ============================================================
wheel_radius = 0.035 * S
wheel_width = 0.012 * S
wheel_spacing = 0.12 * S
gear_attach_y = 0.08 * S
gear_z = -0.13 * S  # wheel center height

for side in [-1, 1]:
    # Wheel
    wheel = create_cylinder(
        f"Wheel_{side}", 12, wheel_radius, wheel_width,
        location=(side * wheel_spacing / 2, gear_attach_y, gear_z),
        rotation=(math.radians(90), 0, 0),
    )
    wheel.rotation_euler[0] = 0
    wheel.rotation_euler[1] = math.radians(90)
    bpy.ops.object.transform_apply(rotation=True)
    assign_material(wheel, mat_wheels)

    # V-strut from fuselage to wheel
    # Front strut
    top_pos = Vector((side * 0.02 * S, gear_attach_y + 0.03 * S, lower_wing_z_pos))
    bot_pos = Vector((side * wheel_spacing / 2, gear_attach_y, gear_z))
    mid = (top_pos + bot_pos) / 2
    diff = bot_pos - top_pos
    length = diff.length
    angle_x = math.atan2(-diff.z, diff.length)
    angle_z = math.atan2(diff.x, -diff.z)

    gear_strut = create_cylinder(
        f"GearStrutF_{side}", 4, strut_thickness, length,
        location=mid[:],
        rotation=(0, angle_z, 0),
    )
    # Recompute rotation properly
    gear_strut.location = mid
    dir_vec = diff.normalized()
    gear_strut.rotation_euler = dir_vec.to_track_quat('Z', 'Y').to_euler()
    assign_material(gear_strut, mat_struts)

    # Rear strut
    top_pos2 = Vector((side * 0.02 * S, gear_attach_y - 0.04 * S, lower_wing_z_pos))
    mid2 = (top_pos2 + bot_pos) / 2
    diff2 = bot_pos - top_pos2
    gear_strut2 = create_cylinder(
        f"GearStrutR_{side}", 4, strut_thickness, diff2.length,
        location=mid2[:],
    )
    gear_strut2.location = mid2
    dir_vec2 = diff2.normalized()
    gear_strut2.rotation_euler = dir_vec2.to_track_quat('Z', 'Y').to_euler()
    assign_material(gear_strut2, mat_struts)

# Axle between wheels
axle = create_cylinder(
    "Axle", 6, strut_thickness * 0.7, wheel_spacing,
    location=(0, gear_attach_y, gear_z),
    rotation=(0, math.radians(90), 0),
)
assign_material(axle, mat_struts)

# Tail skid
tail_skid_y = -fuse_len / 2 + 0.02 * S
tail_skid = create_cylinder(
    "TailSkid", 4, strut_thickness * 0.6, 0.04 * S,
    location=(0, tail_skid_y, -0.05 * S),
    rotation=(math.radians(20), 0, 0),
)
assign_material(tail_skid, mat_struts)

# ============================================================
# TAIL - Horizontal stabilizer + Vertical fin with stripes
# ============================================================
tail_y = -fuse_len / 2 - 0.02 * S

# Horizontal stabilizer
h_stab_span = 0.25 * S
h_stab_chord = 0.08 * S
h_stab_thick = 0.006 * S

h_stab = create_cube(
    "HorizontalStab", 1.0,
    location=(0, tail_y, 0.01 * S),
    scale=(h_stab_span / 2, h_stab_chord / 2, h_stab_thick / 2),
)
bpy.ops.object.transform_apply(scale=True)
assign_material(h_stab, mat_tail_tan)

# Vertical fin with stripes (alternating black and white)
fin_height = 0.1 * S
fin_chord = 0.07 * S
fin_thick = 0.005 * S
num_stripes = 5

for i in range(num_stripes):
    stripe_h = fin_height / num_stripes
    stripe_z = 0.01 * S + stripe_h / 2 + i * stripe_h
    stripe_mat = mat_tail_black if i % 2 == 0 else mat_tail_white

    stripe = create_cube(
        f"FinStripe_{i}", 1.0,
        location=(0, tail_y - 0.01 * S, stripe_z),
        scale=(fin_thick / 2, fin_chord / 2, stripe_h / 2),
    )
    bpy.ops.object.transform_apply(scale=True)
    assign_material(stripe, stripe_mat)

# Rudder extension (slight taper) - just a small piece behind fin
rudder = create_cube(
    "Rudder", 1.0,
    location=(0, tail_y - 0.04 * S, 0.04 * S),
    scale=(fin_thick / 2, 0.02 * S, fin_height * 0.3 / 2),
)
bpy.ops.object.transform_apply(scale=True)
assign_material(rudder, mat_tail_white)

# Iron cross on fuselage sides
cross_fuse_y = -fuse_len * 0.3
cross_fuse_size = 0.03 * S
for side in [-1, 1]:
    cr_fh = create_cube(
        f"CrossH_fuse_{side}", 1.0,
        location=(side * (fuse_radius * 0.85), cross_fuse_y, 0),
        scale=(0.001 * S, cross_fuse_size / 2, cross_fuse_size * 0.3 / 2),
    )
    bpy.ops.object.transform_apply(scale=True)
    assign_material(cr_fh, mat_cross)
    cr_fv = create_cube(
        f"CrossV_fuse_{side}", 1.0,
        location=(side * (fuse_radius * 0.85), cross_fuse_y, 0),
        scale=(0.001 * S, cross_fuse_size * 0.3 / 2, cross_fuse_size / 2),
    )
    bpy.ops.object.transform_apply(scale=True)
    assign_material(cr_fv, mat_cross)

# ============================================================
# FINAL SETUP
# ============================================================
# Select all and apply transforms
bpy.ops.object.select_all(action='SELECT')

# Set origin to world center
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

# Ensure flat shading on everything
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        set_flat_shading(obj)

# Parent all to an empty for easy manipulation
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
root = bpy.context.active_object
root.name = "AlbatrosDIII"

for obj in bpy.data.objects:
    if obj != root and obj.parent is None:
        obj.parent = root

# Model faces +Y (front/nose is at +Y already by construction)
# No extra rotation needed

# ============================================================
# EXPORT
# ============================================================
# Save .blend
bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
print(f"Saved .blend to {BLEND_PATH}")

# Export GLB
bpy.ops.export_scene.gltf(
    filepath=GLB_PATH,
    export_format='GLB',
    use_selection=False,
    export_apply=True,
    export_yup=True,
)
print(f"Exported GLB to {GLB_PATH}")
print("Albatros D.III model generation complete!")
