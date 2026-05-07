"""
ROCKET LAUNCH TO THE MOON — Cinematic Blender Animation
Scene: Earth surface → atmosphere → space → Moon

Timeline (240 frames @ 24fps = 10 seconds):
  0-40:   Rocket on launchpad, engines ignite, smoke
  40-100: Liftoff, climbing through atmosphere, Earth shrinks
  100-160: Breaking through atmosphere into space, stars appear
  160-240: Cruising through space toward Moon
"""
import bpy
import bmesh
import math
import random
from mathutils import Vector

# ============================================================
# SETUP
# ============================================================
# Clean
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for m in list(bpy.data.materials): bpy.data.materials.remove(m)
for mesh in list(bpy.data.meshes): bpy.data.meshes.remove(mesh)
for img in list(bpy.data.images): bpy.data.images.remove(img)
for w in list(bpy.data.worlds): bpy.data.worlds.remove(w)

# Scene settings
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 240
scene.render.fps = 24
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.engine = 'BLENDER_EEVEE'

# ============================================================
# MATERIALS
# ============================================================
def hex_col(h):
    h = h.lstrip('#')
    r, g, b = (int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    return (r, g, b, 1.0)

def mkmat(name, color, emission=0, metallic=0, roughness=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = color
        bsdf.inputs["Emission Strength"].default_value = emission
    bsdf.inputs["Metallic"].default_value = metallic
    return m

M_WHITE     = mkmat("RocketWhite", (0.9, 0.9, 0.9, 1), metallic=0.3, roughness=0.3)
M_SILVER    = mkmat("Silver", (0.7, 0.7, 0.75, 1), metallic=0.8, roughness=0.2)
M_RED       = mkmat("Red", (0.8, 0.1, 0.05, 1), roughness=0.4)
M_DARKGREY  = mkmat("DarkGrey", (0.15, 0.15, 0.15, 1), metallic=0.5)
M_NOZZLE    = mkmat("Nozzle", (0.3, 0.25, 0.2, 1), metallic=0.9, roughness=0.3)
M_WINDOW    = mkmat("Window", (0.2, 0.5, 0.8, 1), metallic=0.1, roughness=0.1)
M_FLAME     = mkmat("Flame", (1, 0.6, 0.1, 1), emission=20)
M_FLAME_HOT = mkmat("FlameHot", (1, 0.9, 0.7, 1), emission=40)

# Earth materials
M_OCEAN     = mkmat("Ocean", (0.05, 0.15, 0.5, 1), roughness=0.3)
M_LAND      = mkmat("Land", (0.15, 0.4, 0.12, 1), roughness=0.8)
M_ICE       = mkmat("Ice", (0.85, 0.9, 0.95, 1), roughness=0.4)
M_CLOUD     = mkmat("Cloud", (1, 1, 1, 1), roughness=0.9)
M_ATMO      = mkmat("Atmosphere", (0.3, 0.6, 1.0, 1), emission=2)

# Moon
M_MOON      = mkmat("Moon", (0.6, 0.58, 0.55, 1), roughness=0.9)
M_CRATER    = mkmat("Crater", (0.45, 0.43, 0.4, 1), roughness=0.95)

# Stars
M_STAR      = mkmat("Star", (1, 1, 0.95, 1), emission=8)

# Launch pad
M_CONCRETE  = mkmat("Concrete", (0.4, 0.38, 0.35, 1), roughness=0.95)
M_METAL     = mkmat("Metal", (0.5, 0.5, 0.5, 1), metallic=0.8, roughness=0.4)

print(">> Building rocket...")

# ============================================================
# ROCKET — Saturn V inspired
# ============================================================
rocket_parts = []

# --- Stage 1 (bottom, largest) ---
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.5, depth=4.0, location=(0, 0, 2.0))
s1 = bpy.context.active_object
s1.name = "Stage1"
s1.data.materials.append(M_WHITE)
rocket_parts.append(s1)

# Stage 1 black stripe
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.505, depth=0.3, location=(0, 0, 0.5))
stripe1 = bpy.context.active_object
stripe1.name = "Stripe1"
stripe1.data.materials.append(M_DARKGREY)
rocket_parts.append(stripe1)

# Stage 1 red stripe (USA flag band)
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.508, depth=0.15, location=(0, 0, 1.5))
red_band = bpy.context.active_object
red_band.name = "RedBand"
red_band.data.materials.append(M_RED)
rocket_parts.append(red_band)

# --- Stage 2 (middle) ---
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.48, depth=2.5, location=(0, 0, 5.25))
s2 = bpy.context.active_object
s2.name = "Stage2"
s2.data.materials.append(M_WHITE)
rocket_parts.append(s2)

# Interstage ring
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.52, depth=0.2, location=(0, 0, 4.1))
inter = bpy.context.active_object
inter.name = "Interstage"
inter.data.materials.append(M_DARKGREY)
rocket_parts.append(inter)

# Stage 2 black band
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.485, depth=0.2, location=(0, 0, 5.8))
stripe2 = bpy.context.active_object
stripe2.name = "Stripe2"
stripe2.data.materials.append(M_DARKGREY)
rocket_parts.append(stripe2)

# --- Stage 3 (top, smallest) ---
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.45, depth=1.5, location=(0, 0, 7.25))
s3 = bpy.context.active_object
s3.name = "Stage3"
s3.data.materials.append(M_WHITE)
rocket_parts.append(s3)

# --- Command Module (cone nose) ---
bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.45, radius2=0.0, depth=1.5, location=(0, 0, 8.75))
nose = bpy.context.active_object
nose.name = "NoseCone"
nose.data.materials.append(M_SILVER)
rocket_parts.append(nose)

# Escape tower (thin rod on top)
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.03, depth=1.2, location=(0, 0, 10.1))
tower = bpy.context.active_object
tower.name = "EscapeTower"
tower.data.materials.append(M_DARKGREY)
rocket_parts.append(tower)

# Escape tower cone tip
bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.06, radius2=0, depth=0.2, location=(0, 0, 10.8))
tip = bpy.context.active_object
tip.name = "TowerTip"
tip.data.materials.append(M_RED)
rocket_parts.append(tip)

# --- Engine nozzles (5 nozzles at bottom) ---
nozzle_positions = [(0, 0), (0.25, 0), (-0.25, 0), (0, 0.25), (0, -0.25)]
for i, (nx, ny) in enumerate(nozzle_positions):
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.12, radius2=0.08, depth=0.4,
                                     location=(nx, ny, -0.2))
    noz = bpy.context.active_object
    noz.name = f"Nozzle_{i}"
    noz.data.materials.append(M_NOZZLE)
    rocket_parts.append(noz)

# --- Fins (4 stabilizer fins) ---
for i in range(4):
    angle = i * math.pi / 2
    fx = math.cos(angle) * 0.5
    fy = math.sin(angle) * 0.5
    bpy.ops.mesh.primitive_cube_add(size=1, location=(fx, fy, 0.3))
    fin = bpy.context.active_object
    fin.name = f"Fin_{i}"
    fin.scale = (0.02, 0.3, 0.5) if i % 2 == 0 else (0.3, 0.02, 0.5)
    fin.data.materials.append(M_DARKGREY)
    rocket_parts.append(fin)

# Join rocket
bpy.ops.object.select_all(action='DESELECT')
for p in rocket_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = rocket_parts[0]
bpy.ops.object.join()
rocket = bpy.context.active_object
rocket.name = "Rocket"
bpy.ops.object.shade_smooth()

print(">> Building Earth...")

# ============================================================
# EARTH — big sphere with vertex colors
# ============================================================
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=50, location=(0, 0, -50))
earth = bpy.context.active_object
earth.name = "Earth"

# Vertex color for land/ocean
bpy.ops.object.mode_set(mode='EDIT')
bm = bmesh.from_edit_mesh(earth.data)
bpy.ops.object.mode_set(mode='OBJECT')

# Use a noise-based approach for land masses
earth.data.materials.append(M_OCEAN)

# Cloud layer
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=24, radius=50.5, location=(0, 0, -50))
clouds = bpy.context.active_object
clouds.name = "Clouds"
# Make cloud material transparent
cloud_mat = bpy.data.materials.new("CloudMat")
cloud_mat.use_nodes = True
cloud_mat.blend_method = 'BLEND' if hasattr(cloud_mat, 'blend_method') else None
bsdf = cloud_mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1)
bsdf.inputs["Alpha"].default_value = 0.3
clouds.data.materials.append(cloud_mat)

# Atmosphere glow
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=24, radius=52, location=(0, 0, -50))
atmo = bpy.context.active_object
atmo.name = "Atmosphere"
atmo_mat = bpy.data.materials.new("AtmoMat")
atmo_mat.use_nodes = True
atmo_mat.blend_method = 'BLEND' if hasattr(atmo_mat, 'blend_method') else None
bsdf_a = atmo_mat.node_tree.nodes["Principled BSDF"]
bsdf_a.inputs["Base Color"].default_value = (0.3, 0.5, 1.0, 1)
bsdf_a.inputs["Alpha"].default_value = 0.08
bsdf_a.inputs["Emission Color"].default_value = (0.3, 0.5, 1.0, 1)
bsdf_a.inputs["Emission Strength"].default_value = 1.5
atmo.data.materials.append(atmo_mat)

print(">> Building Moon...")

# ============================================================
# MOON
# ============================================================
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=24, radius=13, location=(80, 30, 120))
moon = bpy.context.active_object
moon.name = "Moon"
moon.data.materials.append(M_MOON)
bpy.ops.object.shade_smooth()

# Craters (dents on moon surface)
for i in range(20):
    theta = random.uniform(0, math.pi * 2)
    phi = random.uniform(0.2, math.pi - 0.2)
    r = 13.0
    cx = 80 + r * math.sin(phi) * math.cos(theta)
    cy = 30 + r * math.sin(phi) * math.sin(theta)
    cz = 120 + r * math.cos(phi)
    cr = random.uniform(0.5, 2.0)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=cr,
                                          location=(cx, cy, cz))
    crater = bpy.context.active_object
    crater.name = f"Crater_{i}"
    crater.data.materials.append(M_CRATER)

print(">> Building stars...")

# ============================================================
# STARS — scattered bright small spheres
# ============================================================
star_parts = []
for i in range(300):
    dist = random.uniform(200, 500)
    theta = random.uniform(0, math.pi * 2)
    phi = random.uniform(0, math.pi)
    sx = dist * math.sin(phi) * math.cos(theta)
    sy = dist * math.sin(phi) * math.sin(theta)
    sz = dist * math.cos(phi)
    size = random.uniform(0.1, 0.4)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=4, ring_count=3, radius=size,
                                          location=(sx, sy, sz))
    star = bpy.context.active_object
    star.name = f"Star_{i}"
    star.data.materials.append(M_STAR)

print(">> Building launch pad...")

# ============================================================
# LAUNCH PAD
# ============================================================
# Ground plane
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.5))
ground = bpy.context.active_object
ground.name = "LaunchGround"
ground.data.materials.append(M_CONCRETE)

# Launch tower
bpy.ops.mesh.primitive_cube_add(size=1, location=(2, 0, 5))
ltower = bpy.context.active_object
ltower.name = "LaunchTower"
ltower.scale = (0.3, 0.3, 5)
ltower.data.materials.append(M_METAL)

# Tower arm
bpy.ops.mesh.primitive_cube_add(size=1, location=(1, 0, 8))
arm = bpy.context.active_object
arm.name = "TowerArm"
arm.scale = (1.0, 0.1, 0.1)
arm.data.materials.append(M_METAL)

print(">> Building exhaust flame...")

# ============================================================
# EXHAUST FLAME (animated scale)
# ============================================================
bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.6, radius2=0.05, depth=3.0,
                                 location=(0, 0, -2.0))
flame = bpy.context.active_object
flame.name = "Flame"
flame.data.materials.append(M_FLAME)
flame.rotation_euler = (math.pi, 0, 0)  # point down

# Inner hot flame
bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.35, radius2=0.02, depth=2.0,
                                 location=(0, 0, -1.5))
flame_hot = bpy.context.active_object
flame_hot.name = "FlameHot"
flame_hot.data.materials.append(M_FLAME_HOT)
flame_hot.rotation_euler = (math.pi, 0, 0)

# Parent flames to rocket
flame.parent = rocket
flame_hot.parent = rocket

# Animate flame visibility
flame.scale = (0, 0, 0)
flame.keyframe_insert(data_path="scale", frame=1)
flame.scale = (0, 0, 0)
flame.keyframe_insert(data_path="scale", frame=30)
flame.scale = (0.5, 0.5, 0.5)
flame.keyframe_insert(data_path="scale", frame=38)
flame.scale = (1, 1, 1)
flame.keyframe_insert(data_path="scale", frame=45)
flame.scale = (1.2, 1.2, 1.5)
flame.keyframe_insert(data_path="scale", frame=100)
flame.scale = (0.8, 0.8, 2.0)
flame.keyframe_insert(data_path="scale", frame=200)

flame_hot.scale = (0, 0, 0)
flame_hot.keyframe_insert(data_path="scale", frame=1)
flame_hot.scale = (0, 0, 0)
flame_hot.keyframe_insert(data_path="scale", frame=33)
flame_hot.scale = (1, 1, 1)
flame_hot.keyframe_insert(data_path="scale", frame=42)

print(">> Animating rocket trajectory...")

# ============================================================
# ROCKET ANIMATION — launch → space
# ============================================================
# Frame 1-35: sitting on pad
rocket.location = (0, 0, 0)
rocket.keyframe_insert(data_path="location", frame=1)

# Frame 40: start lifting
rocket.location = (0, 0, 0.5)
rocket.keyframe_insert(data_path="location", frame=40)

# Frame 60: climbing
rocket.location = (0, 0, 15)
rocket.keyframe_insert(data_path="location", frame=60)

# Frame 80: high atmosphere
rocket.location = (0, 0, 40)
rocket.keyframe_insert(data_path="location", frame=80)

# Frame 100: breaking atmosphere
rocket.location = (2, 0, 70)
rocket.keyframe_insert(data_path="location", frame=100)

# Frame 130: in space, curving toward moon
rocket.location = (10, 5, 100)
rocket.keyframe_insert(data_path="location", frame=130)

# Frame 160: deep space
rocket.location = (30, 12, 110)
rocket.keyframe_insert(data_path="location", frame=160)

# Frame 200: approaching moon
rocket.location = (55, 20, 115)
rocket.keyframe_insert(data_path="location", frame=200)

# Frame 240: near moon
rocket.location = (72, 26, 118)
rocket.keyframe_insert(data_path="location", frame=240)

# Rocket rotation (slight tilt as it arcs)
rocket.rotation_euler = (0, 0, 0)
rocket.keyframe_insert(data_path="rotation_euler", frame=1)
rocket.rotation_euler = (0, 0, 0)
rocket.keyframe_insert(data_path="rotation_euler", frame=60)
rocket.rotation_euler = (0, -0.2, 0)
rocket.keyframe_insert(data_path="rotation_euler", frame=100)
rocket.rotation_euler = (0, -0.5, 0.1)
rocket.keyframe_insert(data_path="rotation_euler", frame=160)
rocket.rotation_euler = (0, -0.7, 0.15)
rocket.keyframe_insert(data_path="rotation_euler", frame=240)

print(">> Setting up camera...")

# ============================================================
# CAMERA — cinematic tracking
# ============================================================
bpy.ops.object.camera_add(location=(8, -15, 5))
cam = bpy.context.active_object
cam.name = "Camera"
scene.camera = cam
cam.data.lens = 35

# Camera keyframes — follows rocket
# Frame 1: ground level, looking at rocket on pad
cam.location = (8, -15, 5)
cam.keyframe_insert(data_path="location", frame=1)

# Frame 30: slight zoom
cam.location = (6, -12, 4)
cam.keyframe_insert(data_path="location", frame=30)

# Frame 50: rising with rocket
cam.location = (5, -10, 12)
cam.keyframe_insert(data_path="location", frame=50)

# Frame 70: higher, seeing curvature
cam.location = (4, -8, 30)
cam.keyframe_insert(data_path="location", frame=70)

# Frame 90: pulling back, Earth visible
cam.location = (5, -12, 55)
cam.keyframe_insert(data_path="location", frame=90)

# Frame 120: wide shot, Earth below, space above
cam.location = (15, -20, 85)
cam.keyframe_insert(data_path="location", frame=120)

# Frame 160: following rocket in space
cam.location = (25, -10, 105)
cam.keyframe_insert(data_path="location", frame=160)

# Frame 200: Moon coming into view
cam.location = (45, 0, 112)
cam.keyframe_insert(data_path="location", frame=200)

# Frame 240: Moon and rocket together
cam.location = (60, 5, 116)
cam.keyframe_insert(data_path="location", frame=240)

# Track constraint — camera always looks at rocket
track = cam.constraints.new(type='TRACK_TO')
track.target = rocket
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'

print(">> Setting up lighting...")

# ============================================================
# LIGHTING
# ============================================================
# Sun light
bpy.ops.object.light_add(type='SUN', location=(100, -50, 150))
sun = bpy.context.active_object
sun.name = "Sun"
sun.data.energy = 5.0
sun.rotation_euler = (math.radians(40), math.radians(-20), 0)

# Rim light for rocket
bpy.ops.object.light_add(type='POINT', location=(-5, -5, 20))
rim = bpy.context.active_object
rim.name = "RimLight"
rim.data.energy = 500
rim.data.color = (0.8, 0.9, 1.0)

# ============================================================
# WORLD — dark space background
# ============================================================
world = bpy.data.worlds.new("SpaceWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.002, 0.002, 0.01, 1)
bg.inputs["Strength"].default_value = 1

# ============================================================
# RENDER SETTINGS
# ============================================================
scene.render.filepath = r"c:\halo\arkan\ww1-plane-3d\rocket_frames\frame_"
scene.render.image_settings.file_format = 'PNG'

# Save blend file
BLEND = r"c:\halo\arkan\ww1-plane-3d\rocket_launch.blend"
bpy.ops.wm.save_as_mainfile(filepath=BLEND)

print("=" * 50)
print("ROCKET SCENE READY!")
print(f"Blend: {BLEND}")
print("")
print("To render video, run:")
print(f'  blender -b "{BLEND}" -a')
print("")
print("Or open in Blender GUI to preview first.")
print("=" * 50)
