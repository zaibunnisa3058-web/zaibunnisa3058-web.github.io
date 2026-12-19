"""Run Blender in this folder with two frame numbers, first and last."""
import math,sys
from pathlib import Path
import bpy
from mathutils import Vector,Quaternion
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=10
scene.cycles.max_bounces=3
scene.cycles.use_denoising=False
scene.cycles.use_adaptive_sampling=False
scene.render.use_persistent_data=True
scene.render.resolution_x=880
scene.render.resolution_y=740
scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world=bpy.data.worlds.new('Studio')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.81,.87,.98,1)
bg.inputs[1].default_value=.55
target=Vector((62,32,37))
def point(obj):
    obj.rotation_euler=(target-obj.location).to_track_quat('-Z','Y').to_euler()
for xyz,power,size in [((-150,-185,310),2100000,260),((70,300,220),3000000,205),((350,20,120),1450000,180)]:
    bpy.ops.object.light_add(type='AREA',location=target+Vector(xyz))
    o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;point(o)
bpy.ops.object.camera_add(location=target+Vector((135,-254,160)))
cam=bpy.context.object;point(cam)
cam.data.type='ORTHO'
cam.data.clip_end=1600
scene.camera=cam
colors=[(.24,.39,.51),(.65,.70,.72),(.65,.70,.72),(.77,.28,.075),(.07,.49,.38),(.04,.30,.37)]
objs=[]
for j,col in enumerate(colors):
    bpy.ops.wm.stl_import(filepath=str(Path('render',f'part{j}.stl').resolve()))
    obj=bpy.context.object
    mat=bpy.data.materials.new('part'+str(j));mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*col,1)
    shader.inputs['Metallic'].default_value=.62
    shader.inputs['Roughness'].default_value=.28
    obj.data.materials.append(mat)
    objs.append(obj)
for k in range(int(args[0]),int(args[1])+1):
    s=.5-.5*math.cos(math.pi*k/80)
    for obj,dz in zip(objs,[0,22,22,22,45,73]):obj.location.z=s*dz
    cam.location=Vector((62,32,9.4+36.5*s))+Vector((135,-254,160))
    cam.data.ortho_scale=160+24*s
    scene.render.filepath=str(Path('render',f'frame{k:03}.png').resolve())
    bpy.ops.render.render(write_still=True)
