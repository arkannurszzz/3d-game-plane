"""
Blender Python script to generate a low-poly stylized SPAD S.XIII WW1 biplane.
Run with: blender --background --python blender_spad.py
"""

import bpy
import bmesh
import math
import os

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def hex_to_linear(hex_int):
    """Convert a hex color (0xRRGGBB) to linear sRGB tuple (r, g, b, 1.0)."""
    r = ((hex_int >> 16) & 0xFF) / 255.0
    g = ((hex_int >> 8) & 0xFF) / 255.0
    b = (hex_int & 0xFF) / 255.0
    # sRGB to linear approximation
    r = pow(r, 2.2)
    g = pow(g, 2.2)
    b = pow(b, 2.2)
    return (r, g, b, 1.0)


def make_material(name, hex_color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = False
    mat.diffuse_color = hex_to_linear(hex_color)
    return mat


def assign_material(obj, mat):
    obj.data.materials.append(mat)


def set_smooth(obj, smooth=False):
    for poly in obj.data.polygons:
        poly.use_smooth = smooth


def new_cube(name, location, scale, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    assign_material(obj, material)
    set_smooth(obj, False)
    return obj


def new_cylinder(name, vertices, radius, depth, location, rotation, material):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth,
        location=location, rotation=rotation
    )
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(rotation=True)
    assign_material(obj, material)
    set_smooth(obj, False)
    return obj


# ---------------------------------------------------------------------------
# Clear scene
# ---------------------------------------------------------------------------
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for block in bpy.data.meshes:
    if block.users == 0:
        bpy.data.meshes.remove(block)
for block in bpy.data.materials:
    if block.users == 0:
        bpy.data.materials.remove(block)

# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
mat_fuselage = make_material("Fuselage_Tan", 0xC4A86B)
mat_wing     = make_material("Wing_Tan", 0xC4A86B)
mat_cowl     = make_material("Cowl_DarkGrey", 0x555555)
mat_prop     = make_material("Propeller_Wood", 0xA07830)
mat_wheel    = make_material("Wheel_Dark", 0x333333)
mat_strut    = make_material("Strut_Tan", 0xB8956A)
mat_green    = make_material("Tail_Green", 0x009246)
mat_white    = make_material("Tail_White", 0xFFFFFF)
mat_red      = make_material("Tail_Red", 0xCE2B37)

# ---------------------------------------------------------------------------
# Dimensions  (model ~1.5 units long along Y)
# The SPAD has a longer, sleeker fuselage than typical WW1 planes.
# Facing +Y means the nose points toward +Y.
# ---------------------------------------------------------------------------

# === FUSELAGE === (elongated box, tapered toward tail)
# Main body
fuse_length = 1.15
fuse_width  = 0.14
fuse_height = 0.13
fuselage = new_cube("Fuselage", (0, 0.05, 0), (fuse_width, fuse_length / 2, fuse_height / 2), mat_fuselage)

# Taper the rear: scale back vertices toward tail
bpy.ops.object.select_all(action='DESELECT')
fuselage.select_set(True)
bpy.context.view_layer.objects.active = fuselage
bpy.ops.object.mode_set(mode='EDIT')
bm = bmesh.from_edit_mesh(fuselage.data)
for v in bm.verts:
    if v.co.y < -0.2:  # rear portion
        factor = 1.0 - ((-0.2 - v.co.y) / 0.4) * 0.45
        factor = max(factor, 0.4)
        v.co.x *= factor
        v.co.z *= factor
bmesh.update_edit_mesh(fuselage.data)
bpy.ops.object.mode_set(mode='OBJECT')

# === ENGINE COWLING === (rectangular-ish, front of fuselage)
cowl_length = 0.18
cowl = new_cube("EngineCowl", (0, 0.62 + cowl_length / 2, 0),
                (0.16 / 2, cowl_length / 2, 0.14 / 2), mat_cowl)

# Slightly round the cowl by beveling -- just a subtle shaping
# Keep it simple: rectangular cowl is fine for low-poly

# === PROPELLER === (2 blades, flat)
prop_hub = new_cylinder("PropHub", 8, 0.02, 0.03, (0, 0.74, 0), (math.pi / 2, 0, 0), mat_cowl)

blade1 = new_cube("PropBlade1", (0, 0.755, 0), (0.25 / 2, 0.015 / 2, 0.04 / 2), mat_prop)
blade2 = new_cube("PropBlade2", (0, 0.755, 0), (0.04 / 2, 0.015 / 2, 0.25 / 2), mat_prop)

# Rotate blade2 -- actually let's make a proper 2-blade prop
# blade1 is horizontal, blade2 is vertical -- for a 2-blade, delete blade2 and tilt blade1
bpy.data.objects.remove(blade2, do_unlink=True)
# Tilt blade1 slightly
blade1.rotation_euler = (0, math.radians(15), 0)
bpy.ops.object.select_all(action='DESELECT')
blade1.select_set(True)
bpy.context.view_layer.objects.active = blade1
bpy.ops.object.transform_apply(rotation=True)

# Second blade (opposite)
blade2 = new_cube("PropBlade2", (0, 0.755, 0), (0.25 / 2, 0.015 / 2, 0.04 / 2), mat_prop)
blade2.rotation_euler = (0, math.radians(15 + 180), 0)
bpy.ops.object.select_all(action='DESELECT')
blade2.select_set(True)
bpy.context.view_layer.objects.active = blade2
bpy.ops.object.transform_apply(rotation=True)

# === WINGS === (biplane: top wing slightly forward)
wing_span   = 0.95
wing_chord  = 0.22  # front-to-back
wing_thick  = 0.015

# Bottom wing
bot_wing = new_cube("WingBottom", (0, 0.15, -0.05),
                    (wing_span / 2, wing_chord / 2, wing_thick / 2), mat_wing)

# Top wing (slightly forward, slightly wider)
top_wing_span = 1.0
top_wing = new_cube("WingTop", (0, 0.19, 0.14),
                    (top_wing_span / 2, wing_chord / 2, wing_thick / 2), mat_wing)

# === WING STRUTS === (4 vertical struts connecting wings)
strut_positions = [
    (-0.28, 0.17), (0.28, 0.17),   # front pair
    (-0.28, 0.17), (0.28, 0.17),   # we'll use single struts per side
]

# Left front strut
strut_lf = new_cube("StrutLF", (-0.25, 0.17, 0.045),
                    (0.012 / 2, 0.012 / 2, 0.19 / 2), mat_strut)

# Right front strut
strut_rf = new_cube("StrutRF", (0.25, 0.17, 0.045),
                    (0.012 / 2, 0.012 / 2, 0.19 / 2), mat_strut)

# Left rear strut
strut_lr = new_cube("StrutLR", (-0.25, 0.12, 0.045),
                    (0.012 / 2, 0.012 / 2, 0.19 / 2), mat_strut)

# Right rear strut
strut_rr = new_cube("StrutRR", (0.25, 0.12, 0.045),
                    (0.012 / 2, 0.012 / 2, 0.19 / 2), mat_strut)

# Outer struts
strut_lo = new_cube("StrutLO", (-0.38, 0.17, 0.045),
                    (0.01 / 2, 0.01 / 2, 0.19 / 2), mat_strut)
strut_ro = new_cube("StrutRO", (0.38, 0.17, 0.045),
                    (0.01 / 2, 0.01 / 2, 0.19 / 2), mat_strut)

# === TAIL SECTION ===

# Horizontal stabilizer
h_stab = new_cube("HStab", (0, -0.55, 0.02),
                  (0.3 / 2, 0.12 / 2, 0.012 / 2), mat_fuselage)

# Vertical fin (tricolor: green, white, red from left to right when viewed from behind)
# We'll make 3 thin boxes side by side
fin_height = 0.13
fin_depth  = 0.10
fin_thick  = 0.012
stripe_w   = fin_thick / 3  # each stripe width -- actually let's do the 3 colors along the depth (Y) axis

# The tricolor should be visible from the side. So 3 vertical sections along the Y axis.
# Green (rear), White (middle), Red (front-most on fin)
# Actually for French flag on a fin: looking at the left side, it's Blue-White-Red from front to back
# But per the spec: Green, White, Red vertical stripes (Italian flag). Let's follow the spec colors.

stripe_depth = fin_depth / 3

fin_green = new_cube("FinGreen", (0, -0.55 - stripe_depth, 0.02 + fin_height / 2),
                     (fin_thick / 2, stripe_depth / 2, fin_height / 2), mat_green)

fin_white = new_cube("FinWhite", (0, -0.55, 0.02 + fin_height / 2),
                     (fin_thick / 2, stripe_depth / 2, fin_height / 2), mat_white)

fin_red = new_cube("FinRed", (0, -0.55 + stripe_depth, 0.02 + fin_height / 2),
                   (fin_thick / 2, stripe_depth / 2, fin_height / 2), mat_red)

# === LANDING GEAR ===
# Two V-struts from fuselage down to axle, plus 2 wheels

gear_y = 0.22  # under the wings area

# Axle
axle = new_cylinder("Axle", 8, 0.008, 0.34, (0, gear_y, -0.20), (0, math.pi / 2, 0), mat_strut)

# Left wheel
wheel_l = new_cylinder("WheelL", 12, 0.055, 0.02, (-0.14, gear_y, -0.20), (0, math.pi / 2, 0), mat_wheel)

# Right wheel
wheel_r = new_cylinder("WheelR", 12, 0.055, 0.02, (0.14, gear_y, -0.20), (0, math.pi / 2, 0), mat_wheel)

# Left V-strut (front leg)
lv_front = new_cube("GearLF", (0, 0, 0), (0.01 / 2, 0.01 / 2, 0.2 / 2), mat_strut)
# Position: from fuselage bottom center to left wheel
# We'll just angle them
lv_front.location = (-0.06, gear_y + 0.03, -0.10)
lv_front.rotation_euler = (0, math.radians(-20), 0)

lv_rear = new_cube("GearLR", (0, 0, 0), (0.01 / 2, 0.01 / 2, 0.2 / 2), mat_strut)
lv_rear.location = (-0.06, gear_y - 0.03, -0.10)
lv_rear.rotation_euler = (0, math.radians(-20), 0)

rv_front = new_cube("GearRF", (0, 0, 0), (0.01 / 2, 0.01 / 2, 0.2 / 2), mat_strut)
rv_front.location = (0.06, gear_y + 0.03, -0.10)
rv_front.rotation_euler = (0, math.radians(20), 0)

rv_rear = new_cube("GearRR", (0, 0, 0), (0.01 / 2, 0.01 / 2, 0.2 / 2), mat_strut)
rv_rear.location = (0.06, gear_y - 0.03, -0.10)
rv_rear.rotation_euler = (0, math.radians(20), 0)

# === TAIL SKID === (small strut under tail)
tail_skid = new_cube("TailSkid", (0, -0.54, -0.06),
                     (0.008 / 2, 0.01 / 2, 0.06 / 2), mat_strut)

# === COCKPIT === (simple open rectangle cut -- just a dark inset)
mat_cockpit = make_material("Cockpit_Dark", 0x222222)
cockpit = new_cube("Cockpit", (0, 0.08, 0.065 + 0.005),
                   (0.08 / 2, 0.12 / 2, 0.01 / 2), mat_cockpit)

# Small windscreen
mat_glass = make_material("Glass", 0x88AACC)
windscreen = new_cube("Windscreen", (0, 0.15, 0.08),
                      (0.06 / 2, 0.005 / 2, 0.03 / 2), mat_glass)

# === EXHAUST PIPES === (small cylinders on sides of cowl)
exhaust_l = new_cylinder("ExhaustL", 6, 0.008, 0.08,
                         (-0.07, 0.58, 0.02), (math.radians(90), 0, 0), mat_cowl)
exhaust_r = new_cylinder("ExhaustR", 6, 0.008, 0.08,
                         (0.07, 0.58, 0.02), (math.radians(90), 0, 0), mat_cowl)


# ---------------------------------------------------------------------------
# French roundel on fuselage sides (simple colored discs)
# Blue outer, white middle, red center
# ---------------------------------------------------------------------------
mat_blue = make_material("Roundel_Blue", 0x002395)
mat_roundel_white = make_material("Roundel_White", 0xFFFFFF)
mat_roundel_red = make_material("Roundel_Red", 0xED2939)

roundel_y = 0.0  # position along fuselage

# Left side roundels
for side in [-1, 1]:
    x_offset = side * 0.071
    rot = (0, math.pi / 2, 0)

    blue_disc = new_cylinder(f"RoundelBlue_{'L' if side < 0 else 'R'}", 12, 0.04, 0.001,
                             (x_offset, roundel_y, 0.01), rot, mat_blue)
    white_disc = new_cylinder(f"RoundelWhite_{'L' if side < 0 else 'R'}", 12, 0.028, 0.002,
                              (x_offset + side * 0.001, roundel_y, 0.01), rot, mat_roundel_white)
    red_disc = new_cylinder(f"RoundelRed_{'L' if side < 0 else 'R'}", 12, 0.016, 0.003,
                            (x_offset + side * 0.002, roundel_y, 0.01), rot, mat_roundel_red)


# ---------------------------------------------------------------------------
# Flat shading on everything
# ---------------------------------------------------------------------------
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        set_smooth(obj, False)

# ---------------------------------------------------------------------------
# Select all and join? No, keep separate for clarity. Just parent to empty.
# ---------------------------------------------------------------------------

# Apply all transforms
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------
blend_path = r"c:\halo\arkan\ww1-plane-3d\models_src\spad_s13.blend"
glb_path   = r"c:\halo\arkan\ww1-plane-3d\public\models\spad_s13.glb"

# Save .blend
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

# Export GLB
bpy.ops.export_scene.gltf(
    filepath=glb_path,
    export_format='GLB',
    use_selection=False,
    export_apply=True,
)

print(f"Exported GLB to: {glb_path}")
print(f"Saved blend to: {blend_path}")
print("SPAD S.XIII generation complete.")
