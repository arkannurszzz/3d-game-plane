"""
Sopwith Camel WW1 Biplane – Low-Poly Generator for Blender
Run:
  "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" --background --python c:/halo/arkan/ww1-plane-3d/blender_sopwith.py
"""

import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

# ============================================================
# CONFIG
# ============================================================
MODEL_LENGTH = 1.5  # total length along +Y

# Output paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GLB_PATH = os.path.join(SCRIPT_DIR, "public", "models", "sopwith_camel.glb")
BLEND_PATH = os.path.join(SCRIPT_DIR, "models_src", "sopwith_camel.blend")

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
    """Convert 0xRRGGBB integer to linear sRGB tuple."""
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


def set_smooth_flat(obj, flat=True):
    """Set flat or smooth shading."""
    for poly in obj.data.polygons:
        poly.use_smooth = not flat


def add_box(name, size, location, material, rotation=(0, 0, 0)):
    """Add a box primitive, assign material, set flat shading."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size[0], size[1], size[2])
    obj.rotation_euler = rotation
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.data.materials.append(material)
    set_smooth_flat(obj, flat=True)
    return obj


def add_cylinder(name, radius, depth, location, material, segments=12, rotation=(0, 0, 0)):
    """Add a cylinder primitive."""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=segments, radius=radius, depth=depth, location=location
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rotation
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    obj.data.materials.append(material)
    set_smooth_flat(obj, flat=True)
    return obj


# ============================================================
# MATERIALS
# ============================================================
mat_fuselage  = make_mat("Fuselage_Khaki",    0x8B7D3C, roughness=0.85)
mat_wing      = make_mat("Wing_Khaki",        0x9B8D4C, roughness=0.85)
mat_cowl      = make_mat("Engine_Cowl_White",  0xEEEEEE, metallic=0.2, roughness=0.5)
mat_hump      = make_mat("Camel_Hump",        0x6B5D2C, roughness=0.85)
mat_prop      = make_mat("Propeller_Brown",    0x5C3A1E, roughness=0.7)
mat_wheel     = make_mat("Wheel_White",        0xEEEEEE, roughness=0.6)
mat_strut     = make_mat("Strut_Tan",          0xB8956A, roughness=0.7)
mat_tail_blue = make_mat("Tail_Blue",          0x002868, roughness=0.8)
mat_tail_white = make_mat("Tail_White",        0xFFFFFF, roughness=0.8)
mat_tail_red  = make_mat("Tail_Red",           0xBF0A30, roughness=0.8)
mat_engine    = make_mat("Engine_Metal",       0x444444, metallic=0.6, roughness=0.4)
mat_axle      = make_mat("Axle_Metal",         0x555555, metallic=0.5, roughness=0.5)
mat_cockpit   = make_mat("Cockpit_Dark",       0x3A3520, roughness=0.9)
mat_tire      = make_mat("Tire_Rubber",        0x333333, roughness=0.95)

# ============================================================
# SCALE REFERENCE
# ============================================================
# Sopwith Camel real: ~5.7m long, ~2.6m high, ~8.5m wingspan
# We map 5.7m -> 1.5 units
S = MODEL_LENGTH / 5.7  # ~0.263 units per meter

# ============================================================
# FUSELAGE
# ============================================================
# Main body: tapered box. Front wider, rear narrower.
# We'll build it from a couple of boxes for the low-poly look.

# Main fuselage body
fuse_len = 4.2 * S
fuse_w = 0.55 * S
fuse_h = 0.55 * S
fuselage = add_box("Fuselage", (fuse_w, fuse_len, fuse_h), (0, 0.1 * S, 0), mat_fuselage)

# Taper the rear of the fuselage using mesh editing
bm = bmesh.new()
bm.from_mesh(fuselage.data)
bm.verts.ensure_lookup_table()
# Verts with negative Y (rear half) get scaled down
for v in bm.verts:
    if v.co.y < -0.01:
        v.co.x *= 0.55
        v.co.z *= 0.6
# Verts with positive Y (front) slight taper at very front
for v in bm.verts:
    if v.co.y > fuse_len * 0.45:
        v.co.x *= 0.85
        v.co.z *= 0.9
bm.to_mesh(fuselage.data)
bm.free()

# Tail boom (thinner rear section)
tail_len = 1.8 * S
tail_w = 0.3 * S
tail_h = 0.3 * S
tail_boom = add_box("TailBoom", (tail_w, tail_len, tail_h),
                     (0, -fuse_len / 2 - tail_len / 2 + 0.15 * S, 0), mat_fuselage)

# Taper the tail boom toward the back
bm = bmesh.new()
bm.from_mesh(tail_boom.data)
bm.verts.ensure_lookup_table()
for v in bm.verts:
    if v.co.y < 0:
        t = abs(v.co.y) / (tail_len / 2)
        factor = 1.0 - t * 0.45
        v.co.x *= factor
        v.co.z *= factor
bm.to_mesh(tail_boom.data)
bm.free()

# ============================================================
# CAMEL HUMP (twin Vickers gun fairing)
# ============================================================
hump_len = 0.6 * S
hump_w = 0.35 * S
hump_h = 0.2 * S
hump_y = 0.5 * S  # just behind cockpit, toward front
hump = add_box("CamelHump", (hump_w, hump_len, hump_h),
               (0, hump_y, fuse_h / 2 + hump_h / 2 - 0.02 * S), mat_hump)

# Round the hump a bit
bm = bmesh.new()
bm.from_mesh(hump.data)
bm.verts.ensure_lookup_table()
for v in bm.verts:
    if v.co.z > 0:
        # Arch the top
        dist = abs(v.co.x) / (hump_w / 2)
        v.co.z *= (1.0 - dist * 0.3)
bm.to_mesh(hump.data)
bm.free()

# Gun barrels (two small cylinders poking forward from hump)
for side in [-1, 1]:
    gun = add_cylinder("Gun_" + ("L" if side < 0 else "R"),
                       0.015 * S, 0.5 * S,
                       (side * 0.06 * S, hump_y + hump_len / 2 + 0.2 * S,
                        fuse_h / 2 + hump_h * 0.5),
                       mat_engine, segments=6, rotation=(math.pi / 2, 0, 0))

# ============================================================
# COCKPIT (cutout / opening)
# ============================================================
cockpit_len = 0.45 * S
cockpit_w = 0.35 * S
cockpit_h = 0.12 * S
cockpit = add_box("Cockpit", (cockpit_w, cockpit_len, cockpit_h),
                   (0, 0.05 * S, fuse_h / 2 + cockpit_h / 2 - 0.02 * S), mat_cockpit)

# Headrest behind cockpit
headrest = add_box("Headrest", (0.15 * S, 0.12 * S, 0.15 * S),
                    (0, -0.15 * S, fuse_h / 2 + 0.07 * S), mat_fuselage)

# ============================================================
# ENGINE & COWLING
# ============================================================
engine_r = 0.28 * S
engine_d = 0.3 * S
engine_y = fuse_len / 2 + 0.1 * S + engine_d / 2

# White cowling
cowl = add_cylinder("Cowling", engine_r, engine_d,
                    (0, engine_y, 0), mat_cowl, segments=10,
                    rotation=(math.pi / 2, 0, 0))

# Engine cylinders (rotary engine visible from front)
for i in range(7):
    angle = i * (2 * math.pi / 7)
    cyl_r = 0.04 * S
    cyl_d = 0.08 * S
    cx = math.cos(angle) * engine_r * 0.6
    cz = math.sin(angle) * engine_r * 0.6
    cyl = add_cylinder(f"EngineCyl_{i}", cyl_r, cyl_d,
                       (cx, engine_y + engine_d / 2 + cyl_d / 2 - 0.01 * S, cz),
                       mat_engine, segments=6, rotation=(math.pi / 2, 0, 0))

# ============================================================
# PROPELLER
# ============================================================
prop_len = 1.3 * S
prop_w = 0.12 * S
prop_h = 0.02 * S
prop_y = engine_y + engine_d / 2 + 0.02 * S

for i in range(2):
    angle = i * math.pi  # 180 degrees apart
    blade = add_box(f"PropBlade_{i}", (prop_len / 2, prop_h, prop_w),
                    (0, prop_y, 0), mat_prop)
    # Rotate blade around Y
    blade.rotation_euler = (0, angle, 0)
    bpy.ops.object.transform_apply(rotation=True)
    # Twist the blade slightly
    bm = bmesh.new()
    bm.from_mesh(blade.data)
    bm.verts.ensure_lookup_table()
    for v in bm.verts:
        t = v.co.x / (prop_len / 4) if prop_len > 0 else 0
        twist = t * 0.2
        old_y = v.co.y
        old_z = v.co.z
        v.co.y = old_y * math.cos(twist) - old_z * math.sin(twist)
        v.co.z = old_y * math.sin(twist) + old_z * math.cos(twist)
    bm.to_mesh(blade.data)
    bm.free()

# Prop hub
hub = add_cylinder("PropHub", 0.04 * S, 0.05 * S,
                   (0, prop_y, 0), mat_engine, segments=8,
                   rotation=(math.pi / 2, 0, 0))

# ============================================================
# WINGS (Biplane - upper and lower)
# ============================================================
wing_span = 8.5 * S / 2  # half wingspan per side
wing_chord = 0.8 * S
wing_thick = 0.04 * S

# Wing Y positions (along fuselage)
wing_y = 0.35 * S  # wings near front

# Upper wing - slightly above fuselage
upper_wing_z = fuse_h / 2 + 0.35 * S
# Lower wing - at bottom of fuselage
lower_wing_z = -fuse_h / 2 + 0.05 * S

for side_name, side in [("L", -1), ("R", 1)]:
    for level, z_pos, name_prefix in [("Upper", upper_wing_z, "UpperWing"),
                                       ("Lower", lower_wing_z, "LowerWing")]:
        wing = add_box(f"{name_prefix}_{side_name}",
                       (wing_span, wing_chord, wing_thick),
                       (side * wing_span, wing_y, z_pos),
                       mat_wing)

        # Slight dihedral by tapering wing tips up
        bm = bmesh.new()
        bm.from_mesh(wing.data)
        bm.verts.ensure_lookup_table()
        for v in bm.verts:
            # Wing tip rises slightly
            t = abs(v.co.x) / wing_span
            if (side > 0 and v.co.x > 0) or (side < 0 and v.co.x < 0):
                v.co.z += t * 0.03 * S
        bm.to_mesh(wing.data)
        bm.free()

# Upper wing center section (connects left and right)
upper_center = add_box("UpperWingCenter",
                       (fuse_w * 0.9, wing_chord, wing_thick),
                       (0, wing_y, upper_wing_z), mat_wing)

# ============================================================
# WING STRUTS (between upper and lower wings)
# ============================================================
strut_r = 0.015 * S
strut_positions = [0.35, 0.75]  # fraction of half-wingspan

for side in [-1, 1]:
    for frac in strut_positions:
        sx = side * wing_span * frac
        strut_h = upper_wing_z - lower_wing_z
        strut = add_cylinder(f"WingStrut_{sx:.2f}",
                            strut_r, strut_h,
                            (sx, wing_y, (upper_wing_z + lower_wing_z) / 2),
                            mat_strut, segments=6)

# Cabane struts (fuselage to upper wing)
for side in [-1, 1]:
    for dy in [-0.15 * S, 0.15 * S]:
        cabane_h = upper_wing_z - fuse_h / 2
        cx = side * fuse_w * 0.35
        cabane = add_cylinder(f"CabaneStrut_{side}_{dy:.2f}",
                             strut_r * 0.8, cabane_h * 1.1,
                             (cx, wing_y + dy, fuse_h / 2 + cabane_h / 2),
                             mat_strut, segments=6,
                             rotation=(0, 0, side * 0.08))

# ============================================================
# LANDING GEAR
# ============================================================
wheel_r = 0.3 * S
wheel_w = 0.04 * S
gear_z = -fuse_h / 2 - 0.5 * S  # below fuselage

# Axle
axle_span = 0.9 * S
axle = add_cylinder("Axle", 0.012 * S, axle_span * 2,
                    (0, wing_y + 0.05 * S, gear_z),
                    mat_axle, segments=6,
                    rotation=(0, math.pi / 2, 0))

# Wheels
for side in [-1, 1]:
    # Wheel rim (white torus-like using cylinder)
    wheel = add_cylinder(f"Wheel_{side}",
                        wheel_r, wheel_w,
                        (side * axle_span, wing_y + 0.05 * S, gear_z),
                        mat_wheel, segments=12,
                        rotation=(0, math.pi / 2, 0))

    # Tire (slightly larger dark ring)
    tire = add_cylinder(f"Tire_{side}",
                       wheel_r * 1.05, wheel_w * 1.3,
                       (side * axle_span, wing_y + 0.05 * S, gear_z),
                       mat_tire, segments=12,
                       rotation=(0, math.pi / 2, 0))

    # Spoke effect - just make the wheel disc white, tire is the rim
    # Actually let's add a hub
    whub = add_cylinder(f"WheelHub_{side}",
                       wheel_r * 0.15, wheel_w * 1.5,
                       (side * axle_span, wing_y + 0.05 * S, gear_z),
                       mat_axle, segments=6,
                       rotation=(0, math.pi / 2, 0))

# V-struts from fuselage to axle
for side in [-1, 1]:
    # Front V-strut
    v_target_x = side * axle_span * 0.7
    v_start_x = side * fuse_w * 0.2
    dx = v_target_x - v_start_x
    dz = gear_z - (-fuse_h / 2)
    strut_len = math.sqrt(dx * dx + dz * dz + (0.15 * S) ** 2)
    angle = math.atan2(dz, abs(dx))

    for dy_off, label in [(-0.12 * S, "F"), (0.18 * S, "R")]:
        vstrut = add_cylinder(f"GearStrut_{side}_{label}",
                             strut_r, strut_len,
                             ((v_start_x + v_target_x) / 2,
                              wing_y + dy_off,
                              (-fuse_h / 2 + gear_z) / 2),
                             mat_strut, segments=6,
                             rotation=(0, side * (-angle - math.pi / 2 + 0.15), 0))

# Tail skid
skid_len = 0.2 * S
tail_end_y = -fuse_len / 2 - tail_len + 0.15 * S
skid = add_cylinder("TailSkid", 0.01 * S, skid_len,
                    (0, tail_end_y + 0.1 * S, -fuse_h / 2 - skid_len / 2 + 0.05 * S),
                    mat_strut, segments=6)

# ============================================================
# HORIZONTAL STABILIZER
# ============================================================
hstab_span = 1.2 * S
hstab_chord = 0.5 * S
hstab_thick = 0.025 * S
hstab_y = tail_end_y + 0.15 * S

hstab = add_box("HStabilizer", (hstab_span, hstab_chord, hstab_thick),
                (0, hstab_y, 0.06 * S), mat_fuselage)

# Elevator (slightly different angle at rear)
elevator = add_box("Elevator", (hstab_span * 0.9, hstab_chord * 0.35, hstab_thick * 0.8),
                   (0, hstab_y - hstab_chord / 2 - 0.05 * S, 0.06 * S), mat_fuselage)

# ============================================================
# VERTICAL TAIL FIN with RAF tricolor (Blue, White, Red stripes)
# ============================================================
vfin_height = 0.5 * S
vfin_chord = 0.45 * S
vfin_thick = 0.02 * S
vfin_y = hstab_y
vfin_z = 0.06 * S + vfin_height / 2

# We create 3 vertical stripes side by side
stripe_chord = vfin_chord / 3

# Blue stripe (front/left when viewed from side = the leading portion)
for i, (mat_stripe, label) in enumerate([(mat_tail_blue, "Blue"),
                                          (mat_tail_white, "White"),
                                          (mat_tail_red, "Red")]):
    stripe_y_off = (1 - i) * stripe_chord  # blue at front, red at rear
    stripe = add_box(f"TailFin_{label}",
                     (vfin_thick, stripe_chord, vfin_height),
                     (0, vfin_y + stripe_chord - stripe_y_off, vfin_z),
                     mat_stripe)

    # Taper the top
    bm = bmesh.new()
    bm.from_mesh(stripe.data)
    bm.verts.ensure_lookup_table()
    for v in bm.verts:
        if v.co.z > 0:
            t = v.co.z / (vfin_height / 2)
            v.co.y *= (1.0 - t * 0.35)
    bm.to_mesh(stripe.data)
    bm.free()

# Rudder (small extension behind fin)
rudder = add_box("Rudder", (vfin_thick * 0.8, 0.12 * S, vfin_height * 0.7),
                 (0, vfin_y - vfin_chord / 2 - 0.04 * S, vfin_z - 0.04 * S),
                 mat_tail_red)

# ============================================================
# RIGGING WIRES (optional thin cylinders for visual detail)
# ============================================================
wire_r = 0.004 * S
# Cross wires between struts on each side
for side in [-1, 1]:
    x1 = side * wing_span * strut_positions[0]
    x2 = side * wing_span * strut_positions[1]
    dx = x2 - x1
    wire_len = math.sqrt(dx * dx + (upper_wing_z - lower_wing_z) ** 2)

    # Diagonal wire 1
    wire1 = add_cylinder(f"Wire_{side}_1", wire_r, wire_len,
                        ((x1 + x2) / 2, wing_y,
                         (upper_wing_z + lower_wing_z) / 2),
                        mat_strut, segments=4,
                        rotation=(0, 0, side * math.atan2(upper_wing_z - lower_wing_z, abs(dx))))

# ============================================================
# EXHAUST PIPE (small detail on right side)
# ============================================================
exhaust = add_cylinder("Exhaust", 0.02 * S, 0.3 * S,
                       (fuse_w / 2 + 0.02 * S, engine_y - 0.2 * S, -0.05 * S),
                       mat_engine, segments=6,
                       rotation=(math.pi / 2, 0, 0.3))

# ============================================================
# JOIN ALL INTO ONE OBJECT (optional, cleaner export)
# ============================================================
bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.objects.active = fuselage
bpy.ops.object.join()

# Rename
fuselage.name = "SopwithCamel"

# Set origin to center
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')

# Move to world origin
fuselage.location = (0, 0, 0)

# Flat shade the final object
set_smooth_flat(fuselage, flat=True)

# ============================================================
# EXPORT
# ============================================================

# Ensure output directories exist
os.makedirs(os.path.dirname(GLB_PATH), exist_ok=True)
os.makedirs(os.path.dirname(BLEND_PATH), exist_ok=True)

# Save .blend
bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
print(f"Saved .blend to: {BLEND_PATH}")

# Export GLB
bpy.ops.export_scene.gltf(
    filepath=GLB_PATH,
    export_format='GLB',
    use_selection=False,
    export_apply=True,
    export_materials='EXPORT',
)
print(f"Exported GLB to: {GLB_PATH}")
print("Sopwith Camel generation complete!")
