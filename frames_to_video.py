"""Convert PNG frames to AVI video using Blender's VSE"""
import bpy
import os

# Clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 240
scene.render.fps = 24
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080

# Create sequence editor
if not scene.sequence_editor:
    scene.sequence_editor_create()

seq = scene.sequence_editor

# Add image strip
frames_dir = r"c:\halo\arkan\ww1-plane-3d\rocket_frames"
files = sorted([f for f in os.listdir(frames_dir) if f.endswith('.png')])

strip = seq.sequences.new_image(
    name="RocketFrames",
    filepath=os.path.join(frames_dir, files[0]),
    channel=1,
    frame_start=1,
    fit_method='ORIGINAL'
)
for f in files[1:]:
    strip.elements.append(f)

# Output as AVI JPEG
scene.render.filepath = r"c:\halo\arkan\ww1-plane-3d\rocket_launch.avi"
scene.render.image_settings.file_format = 'AVI_JPEG'
scene.render.image_settings.quality = 90

bpy.ops.render.render(animation=True)
print("VIDEO DONE:", scene.render.filepath)
