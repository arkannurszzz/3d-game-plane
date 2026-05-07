import bpy
import math

# =========================
# CLEAN SCENE
# =========================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# =========================
# MATERIAL SIMPLE
# =========================
def mat(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    return m

RED = mat("Red", (0.8, 0.1, 0.1))
BLACK = mat("Black", (0.05, 0.05, 0.05))

# =========================
# NOTE: Plane faces -Y in Blender so that after glTF export
# (Y → -Z), the nose points +Z in Three.js (forward direction)
# NOSE = -Y, TAIL = +Y
# =========================

# =========================
# FUSELAGE (FIXED SHAPE)
# =========================
bpy.ops.mesh.primitive_cube_add()
fuse = bpy.context.object
fuse.scale = (0.12, 0.28, 0.11)
fuse.data.materials.append(RED)

# =========================
# ENGINE (BESAR & BULAT) — at NOSE (-Y)
# =========================
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.12, depth=0.10, location=(0,-0.38,0))
eng = bpy.context.object
eng.rotation_euler = (math.pi/2,0,0)
eng.data.materials.append(BLACK)

# =========================
# WINGS (BETTER POSITION)
# =========================
def wing(z, span, y):
    bpy.ops.mesh.primitive_cube_add(location=(0,-y,z))  # flip Y
    w = bpy.context.object
    w.scale = (span, 0.08, 0.015)
    w.data.materials.append(RED)
    return w

wing(-0.10, 0.5, 0.05)   # bottom
wing(0.02, 0.52, 0.07)   # middle
wing(0.16, 0.55, 0.09)   # top

# =========================
# STRUTS (LEBIH TEBAL)
# =========================
for x in [-0.25, 0.25]:
    for z1, z2 in [(-0.10,0.02),(0.02,0.16)]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=(z2-z1), location=(x,-0.07,(z1+z2)/2))
        s = bpy.context.object
        s.data.materials.append(BLACK)

# =========================
# TAIL (SMALL) — at TAIL (+Y)
# =========================
bpy.ops.mesh.primitive_cube_add(location=(0,0.28,0))
tail = bpy.context.object
tail.scale = (0.06,0.08,0.04)
tail.data.materials.append(RED)

# =========================
# WHEELS — slightly toward nose
# =========================
for x in [-0.14,0.14]:
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.02, location=(x,-0.1,-0.22))
    w = bpy.context.object
    w.rotation_euler = (0,math.pi/2,0)
    w.data.materials.append(BLACK)

# =========================
# PROPELLER — at NOSE (-Y, furthest front)
# =========================
for i in range(2):
    bpy.ops.mesh.primitive_cube_add(location=(0,-0.45,0))
    p = bpy.context.object
    p.scale = (0.3,0.03,0.01)
    p.rotation_euler = (0,i*math.pi,0)
    p.data.materials.append(BLACK)

# =========================
# FINAL
# =========================
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.shade_flat()

# Join all into one
bpy.ops.object.join()
bpy.context.active_object.name = "FokkerDrI"
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')

# Export
import os
GLB = r"c:\halo\arkan\ww1-plane-3d\public\models\fokker_dr1.glb"
BLEND = r"c:\halo\arkan\ww1-plane-3d\models_src\fokker_dr1.blend"
os.makedirs(os.path.dirname(BLEND), exist_ok=True)

bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB',
                           use_selection=False, export_apply=True,
                           export_materials='EXPORT')
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("DONE! Exported:", GLB)
