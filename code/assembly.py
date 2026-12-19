"""Blender 4.3. Run in a folder with the meshes from geometry.py.
blender -b -t 5 -P ../assembly.py -- rack 0 80
"""
import math,sys
from pathlib import Path
import bpy
from mathutils import Vector,Quaternion
args=sys.argv[sys.argv.index('--')+1:]
job=args[0];rack=job=='rack'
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
target=Vector((90,50,53) if rack else (0,0,27))
def point(obj):
    obj.rotation_euler=(target-obj.location).to_track_quat('-Z','Y').to_euler()
for xyz,power,size in [((-150,-185,310),2100000,260),((70,300,220),3000000,205),((350,20,120),1450000,180)]:
    bpy.ops.object.light_add(type='AREA',location=target+Vector(xyz))
    o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;point(o)
bpy.ops.object.camera_add(location=target+Vector((135,-254,160) if rack else (125,-245,142)))
cam=bpy.context.object;point(cam)
if not rack:cam.rotation_euler=(cam.rotation_euler.to_quaternion()@Quaternion((0,0,1),math.radians(62))).to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=244 if rack else 260
cam.data.clip_end=1600;scene.camera=cam
colors=[(.31,.48,.59),(.038,.30,.36)] if rack else [(.68,.31,.073),(.14,.255,.343),(.54,.62,.7)]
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
    # Flat end faces must stay coplanar across STL triangulation.
    if not rack:
        for poly in obj.data.polygons:
            poly.use_smooth=abs(poly.normal.z)<0.05
        split=obj.modifiers.new('Preserve end edges','EDGE_SPLIT')
        split.split_angle=.4
    objs.append(obj)
for k in range(int(args[1]),int(args[2])+1):
    # Start closed. Lift the cover, or separate the fitted surfaces along the common axis.
    t=.5-.5*math.cos(math.pi*k/80)
    if rack:
        objs[1].location.z=t*96
        cam.location=Vector((90,50,6+48*t))+Vector((135,-254,160))
        cam.data.ortho_scale=241+30*t
    else:
        objs[0].location.z=0
        objs[1].location.z=-66*t
        objs[2].location.z=89*t
        cam.location=Vector((0,0,15+18*t))+Vector((125,-245,142))
        cam.data.ortho_scale=120+130*t
    scene.render.filepath=str(Path('render',f'frame{k:03}.png').resolve())
    bpy.ops.render.render(write_still=True)
