import bpy, bmesh, math, random, sys, os
from mathutils import Vector
from math import pi,sin,cos
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE'
sc.eevee.taa_render_samples=12
sc.view_settings.view_transform='Standard'
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_percentage=100
root=os.path.dirname(os.path.abspath(__file__))
R=random.Random(42)
bpy.context.preferences.filepaths.save_version=0
def link(ob): sc.collection.objects.link(ob); return ob


def hexc(h):
    h = h.lstrip('#'); return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def mat(name, col, rough=0.6, metal=0.0, emit=None, emit_s=0.0, spec=0.4):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    try: b.inputs['Specular IOR Level'].default_value = spec
    except Exception: pass
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = emit_s
    return m


def prim(kind, name, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), m=None, parent=None, **kw):
    fn = {'cube': bpy.ops.mesh.primitive_cube_add, 'cyl': bpy.ops.mesh.primitive_cylinder_add, 'sphere': bpy.ops.mesh.primitive_uv_sphere_add,
          'ico': bpy.ops.mesh.primitive_ico_sphere_add, 'torus': bpy.ops.mesh.primitive_torus_add, 'cone': bpy.ops.mesh.primitive_cone_add,
          'plane': bpy.ops.mesh.primitive_plane_add}[kind]
    fn(location=loc, rotation=rot, **kw); ob = bpy.context.active_object; ob.name = name; ob.scale = scale
    if m: ob.data.materials.append(m)
    if parent: ob.parent = parent
    return ob


def bevel(ob, w=0.01, seg=3):
    md = ob.modifiers.new('bev', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'; return ob


def smooth_sh(ob):
    for p in ob.data.polygons: p.use_smooth = True
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); link(e); e.location = loc
    if parent: e.parent = parent
    return e


def kf(ob, path, f, idx=-1): ob.keyframe_insert(path, frame=f, index=idx)



world=sc.world=bpy.data.worlds.new('Twilight')
world.color=(.42,.38,.59)
bpy.ops.object.light_add(type='SUN',location=(-5,-6,10))
sun=bpy.context.object
sun.rotation_euler=Vector((1,.48,-.51)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=4
sun.data.color=(1,.61,.35)
sun.data.angle=.055
bpy.ops.object.camera_add()
cam=sc.camera=bpy.context.object
materials={}
def M(c):
 if c not in materials:
  col=hexc(c); materials[c]=mat(c,col,.8,emit=col,emit_s=.83 if c in ['ffce84','ffeda3'] else .17)
 return materials[c]
def group(name):
 global G
 previous=[o for o in sc.objects if o.type in ('MESH','EMPTY')]
 if previous:bpy.data.batch_remove(previous)
 G=empty(name)
 for o in sc.objects:
  if o.type=='EMPTY':o.hide_render=o!=G
 return G
def B(name,x,y,z,w,d,h,c,bev=0,rot=0):
 global mesh
 if not mesh:
  bpy.ops.mesh.primitive_cube_add();o=bpy.context.object;mesh=o.data
 else:o=link(bpy.data.objects.new(name,mesh.copy()))
 o.name=name;o.parent=G;o.location=x,y,z;o.rotation_euler.y=rot
 for v in o.data.vertices:v.co.x*=w/2;v.co.y*=d/2;v.co.z*=h/2
 if o.data==mesh:
  mesh=o.data.copy()
  for v in mesh.vertices:v.co=tuple(1 if a>0 else -1 for a in v.co)
 o.data.materials.append(M(c))
 if bev:bevel(o,bev)
 return o
mesh=None
def disk(x,y,z,r,c,d=.06):
 return prim('cyl','Disc',(x,y,z),(pi/2,0,0),m=M(c),parent=G,vertices=48,radius=r,depth=d)
def render(name,loc,target,width,ortho=False):
 for o in sc.objects:
  if o.parent:o.hide_render=o.parent!=G
 cam.location=loc;cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 cam.data.type='ORTHO' if ortho else 'PERSP'
 cam.data.ortho_scale=width;cam.data.lens=width;cam.data.clip_end=400
 sc.render.resolution_x,sc.render.resolution_y=(1408,792) if ortho else (2880,1620)
 sc.render.filepath=os.path.join(root,name+'.png')
 bpy.ops.render.render(write_still=True)
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA'
   area.spaces.active.overlay.show_overlays=False
 sc.render.filepath='//'+name+'.png'
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,name+'.blend'),relative_remap=False)
ink='282538'; trim='514862';cream='f2dbbe';glass='485073';gold='f5a139'
for name in ('bus','car','plane'):
 group(name)
 if name=='plane':
  prim('sphere','Hull',(0,0,0),scale=(5,.62,.66),m=M(cream),parent=G)
  B('Fin',-3.8,0,.78,.87,.16,1.85,'bb3549',.08,-.48)
  for side in [-1,1]:
   wing=B('Wing',-.8,side*2.3,0,1.2,4.5,.12,'adb4ca',.05);wing.rotation_euler.z=side*.44
   prim('sphere','Engine',(-.22,side*2.3,-.38),scale=(.94,.39,.4),m=M('b94353'),parent=G)
   for i in range(-8,10):
    x=i*.34;disk(x,side*.6*math.sqrt(1-(x/5)**2),.13,.096,glass)
  B('Cockpit',3.89,0,.23,.6,.72,.19,ink,.09)
  render(name,(8,-21,-5),(0,0,0),12,True)
 else:
  bus=name=='bus';L=4.3 if bus else 2.22;paint=gold if bus else 'be394b'
  B('Body',0,0,.8,2*L,1.95,.93,paint,.19)
  B('Cab',-.23,0,1.59 if bus else 1.2,L*1.85 if bus else 2.72,1.84,1.62 if bus else .87,paint,.19)
  for s in [-1,1]:
   for j in [-1,1]:
    for r,c,off in [(.43,ink,0),(.25,'a69fad',.14),(.15,trim,.19),(.065,cream,.21)]:
     disk(j*L*.68,s*(.91+off),.44,r,c,.3 if not off else .05)
   for i in range(10 if bus else 2):
    B('Window',-3.75+.78*i if bus else -.8+i*1.2,s*.925,1.84 if bus else 1.36,.69 if bus else 1.08,.046,.83 if bus else .43,glass,.022)
   B('Stripe',0,s*.982,.94,L*1.93,.03,.085,ink if bus else cream)
   B('Lamp',L-.1,s*.91,.81,.22,.14,.23,'ffeda3',.05)
   B('Mirror',L*.72,s*1.08,1.42,.21,.36,.16,ink,.06)
  if bus:
   B('Door',2.04,-.996,1.36,.94,.05,1.94,ink)
   for x in (1.83,2.26):B('Pane',x,-1.03,1.42,.36,.03,1.63,glass)
  B('Windshield',3.75 if bus else 1.13,0,1.8 if bus else 1.35,.05,1.64,.89 if bus else .43,glass)
  render(name,(1,-24,3),(0,0,1.2),L*2.24,True)
group('Academy')
B('Street',0,0,-.12,90,40,.24,'56516a')
for i in range(-8,9):B('Paint',i*4,-5,.01,2.25,.2,.02,cream)
B('Curb',0,1,.13,80,2,.26,cream)
B('Brick',0,7,6,36,8,12,'b3665c')
for j in range(4):
 B('Cornice',0,7,3*j+3,36.6,8.6,.32,cream)
 for i in range(-8,9):
  x=i*2
  B('Reveal',x,2.96,1.65+j*3,1.68,.21,2.13,cream)
  for k in [-1,1]:B('Pane',x+k*.38,2.82,1.65+j*3,.7,.08,1.88,R.choice([glass,'687590','ffce84']))
  B('Transom',x,2.75,2+j*3,1.6,.08,.08,cream)
B('Clocktower',0,3,6.72,6,3,13.44,'e5ac83')
B('Crown',0,3,13.51,6.6,3.5,.39,trim)
for x in [-2.7,2.7]:B('Pier',x,1.5,6.6,.42,.5,13,cream)
for x in [-1.55,0,1.55]:
 B('Entrance',x,1.44,2,1.48,.22,3.7,glass)
 B('Pull',x+.5,1.29,1.8,.09,.1,.8,cream)
B('Awning',0,1,4.1,6,2,.38,trim)
for y,r,c in [(1.39,2,ink),(1.26,1.82,cream)]:disk(0,y,9.6,r,c,.19)
for i in range(12):
 a=i*pi/6;B('Hour',1.55*sin(a),1.12,9.6+1.55*cos(a),.09,.06,.28,ink,rot=a)
for a,l in [(1.84,.93),(3.14,1.37)]:B('Hand',l/2*sin(a),1,9.6+l/2*cos(a),.14,.08,l,ink,rot=a)
for x in [-16,-12,11,15]:
 B('Trunk',x,.9,2,.55,.5,4,'513641')
 for j in range(22):prim('ico','Leaves',(x+R.uniform(-2,2),R.uniform(.6,2),R.uniform(4,7)),scale=(1.7,1.57,1.28),m=M(R.choice(['415454','68764c','8c864d'])),parent=G,subdivisions=2)
render('school',(4,-32,5),(0,3,6.8),32)
group('Court')
B('Concrete',0,0,-.16,46,24,.32,'ad8281')
for x in range(-20,21,4):B('Joint',x,0,.002,.014,24,.003,'664e63')
for y in range(-10,12,3):B('Joint',0,y,.002,42,.014,.003,'664e63')
for y in [-3,5]:B('Baseline',0,y,.006,30,.08,.01,cream)
for x in [-9,0,9]:B('Paint',x,1,.007,.074,8,.01,cream)
prim('torus','Centre',(0,1,.006),parent=G,m=M(cream),major_radius=2,minor_radius=.035,major_segments=96,minor_segments=6)
B('Parapet',0,9,.32,44,.44,.64,'907784')
for x in range(-21,22,3):B('Post',x,9,1.92,.1,.12,3.84,trim)
for z in [.68,3.78]:B('Rail',0,9,z,44,.1,.085,trim)
for x in range(-170,171):
 for s in [-1,1]:B('Mesh',x*.133,9,2.23,.009,.012,3.72,trim,rot=s*.59)
B('Stairwell',-10,6,2.3,6,5,4.6,'c18b79')
B('Eave',-10,6,4.63,6.56,5.55,.33,trim)
B('Frame',-8.5,3.45,1.47,1.73,.22,2.94,ink)
B('Exit',-8.5,3.3,1.4,1.56,.12,2.8,glass)
B('Bar',-8.5,3.2,1.21,1.43,.15,.11,cream)
for i in range(90):
 x=R.uniform(-72,72);y=R.uniform(18,70);h=R.uniform(1,10)
 B('Skyline',x,y,h/2-2,3.8,4,h,R.choice(['87708b','716688','99839b']))
 B('HVAC',x,y,h-1.6,1.6,2,.8,trim)
 for j in range(5):
  for k in range(3):B('Lights',x+k-1,y-2.03,h-3-j*.96,.64,.08,.5,R.choice([glass,'ffce84','978ba8']))
render('roof',(0,-14,2.24),(0,2,1.64),31)
render('low',(0,-11,.7),(0,3,2.42),29)
# Additional modular props and classroom
def furniture(x,y):
 for dx in (-.58,.58):
  for dy in (-.28,.28):B('Desk leg',x+dx,y+dy,.42,.05,.05,.84,trim)
  B('Brace',x+dx,y,.15,.05,.63,.045,trim)
 B('Shelf',x,y,.68,1.28,.66,.06,trim)
 B('Maple',x,y,.88,1.43,.8,.1,'d59a64',.035)
 for dx in (-.25,.25):
  for dy in (-.19,.19):B('Chair leg',x+dx,y-.7+dy,.27,.045,.045,.54,trim)
  B('Back',x+dx,y-.9,.8,.05,.05,.69,trim)
 B('Seat',x,y-.7,.54,.62,.52,.07,'c1845c',.03)
 B('Backrest',x,y-.94,1.04,.64,.08,.29,'c1845c',.035)
def locker(x,y):
 B('Case',x,y,1.07,.67,.6,2.14,trim,.02)
 B('Door',x,y-.314,1.07,.625,.045,2.09,'63859a',.02)
 B('Label',x,y-.35,1.88,.23,.03,.11,cream)
 B('Pull',x-.21,y-.37,1,.06,.07,.24,ink)
 for h in [.2,1.54]:
  for j in range(4):B('Vent',x,y-.35,h+.06*j,.38,.023,.024,trim)
def books(x,y,z):
 for i,col in enumerate(['bb4342','517073','e6a54a']):
  B('Cover',x,y,z+.071*i,.45,.32,.068,col,.012)
  B('Paper',x+.01,y-.01,z+.071*i,.44,.32,.043,cream)
def bag(x,y,z):
 B('Pack',x,y,z+.39,.68,.41,.78,'224e67',.12)
 B('Flap',x,y-.19,z+.26,.53,.19,.36,'437a88',.08)
 B('Zip',x,y-.29,z+.34,.41,.02,.025,gold)
 B('Patch',x,y-.21,z+.59,.13,.04,.13,cream,.014,pi/4)
 for dx in [-.24,.24]:B('Strap',x+dx,y+.24,z+.42,.1,.19,.65,ink,.04)
 prim('torus','Carry loop',(x,y,z+.77),(pi/2,0,0),parent=G,m=M(ink),major_radius=.11,minor_radius=.026)
def bench(x,y):
 for dx in [-1,1]:
  for dy in [-.26,.26]:B('Foot',x+dx,y+dy,.24,.08,.08,.48,ink)
  B('Back',x+dx,y+.26,.77,.08,.08,.74,ink)
 for i in range(4):B('Slat',x,y-.27+.18*i,.51,2.64,.16,.08,'bf774e',.023)
 for i in range(3):B('Backrest',x,y+.23,.75+.17*i,2.64,.08,.15,'bf774e',.02)
for name,fn,focus,width in [('desk',lambda:furniture(0,0),.6,3),('locker',lambda:locker(0,0),1,4.6),('books',lambda:books(0,0,0),.08,.88),('bag',lambda:bag(0,0,0),.44,1.94),('bench',lambda:bench(0,0),.62,3.2)]:
 group(name);fn();render(name,(4,-12,4),(0,0,focus),width,True)
group('Classroom')
B('Floor',0,1,-.09,21,18,.18,'a66f55')
for j in range(-19,20):B('Seam',0,j*.44,0,20,.012,.004,'654955')
B('Wall',0,5,2.5,20,.3,5,cream)
B('Wainscot',0,4.79,.75,20,.18,1.5,'6b8c8a')
B('Trim',0,4.64,1.5,20,.16,.1,trim)
B('Board frame',0,4.52,2.53,6.3,.17,2.54,'89533a')
B('Chalkboard',0,4.4,2.53,6,.13,2.26,'254747')
B('Tray',0,4.24,1.3,6.28,.35,.11,'d39568')
for x in [-1,1.43,1.6]:B('Chalk',x,4.18,1.39,.13,.05,.05,cream)
for i in range(8):locker(-4.1-i*.67,4.18)
for i in range(3):
 B('Window',5.12+2.2*i,4.57,2.91,2.13,.15,3.44,'ffce84')
 B('Sash',5.12+2.2*i,4.42,2.72,2.13,.12,.09,cream)
for i in [-1,0,1]:
 for j in [-1,1]:
  x=i*3.95+j*.94;furniture(x,-1.9);furniture(x,2.4)
  books(x,2.43,.97)
bag(-2.24,2,0);bag(4.88,-1.82,.94)
B('Ceiling',0,0,4.45,35,24,.14,'a18a89')
for j in range(-9,10):
 B('Strip',2*j,0,4.375,.03,24,.024,trim)
for i in [-6,0,6]:
 for j in [-3,0,2]:
  B('Housing',i,j,4.32,3,.48,.12,trim)
  B('Light',i,j,4.24,2.86,.42,.08,'ffeda3')
B('Moulding',0,4.77,4.29,25,.22,.21,trim)
render('classroom',(1,-8,1.71),(0,3,1.91),27)
group('Hall')
B('Floor',0,0,-.1,30,16,.2,'987d76')
B('Wall',0,3,2.5,30,.22,5,'e9c298')
for j in range(-20,21):
 if abs(j)>2:locker(.7*j,2.53)
for x in [-.8,.8]:
 B('Door',x,2.82,1.38,1.58,.18,2.76,'794844')
 B('Window',x,2.7,1.89,1.19,.14,1.34,'ffce84')
 B('Handle',x*.25,2.61,1.15,.07,.13,.5,cream)
for x in [-6,6]:bench(x,1.25)
bag(-5.54,1.27,.56)
for j in range(-14,15):
 B('Grout',j,0,.002,.018,16,.004,trim)
 B('Grout',0,j,.002,30,.018,.004,trim)
B('Ceiling',0,0,3.33,35,24,.14,'a18a89')
for j in range(-9,10):
 B('Strip',2*j,0,3.255,.03,24,.024,trim)
for i in [-6,0,6]:
 for j in [-3,0,2]:
  B('Housing',i,j,3.2,3,.48,.12,trim)
  B('Light',i,j,3.12,2.86,.42,.08,'ffeda3')
B('Moulding',0,2.77,3.17,25,.22,.21,trim)
render('hall',(-2,-6,1.24),(0,2,1.37),24)
