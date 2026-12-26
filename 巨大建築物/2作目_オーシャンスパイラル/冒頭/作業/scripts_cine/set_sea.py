import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import seamesh as M
S=reset();C=coll('海面')
def val(g,n,v):
    x=g.n('ShaderNodeValue');x.name=n;x.outputs[0].default_value=v;return V(g,x.outputs[0])
def mat_sea(dusk):
    m=bpy.data.materials.new('海面_夕' if dusk else '海面_昼');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();g=G(nt);o=g.n('ShaderNodeOutputMaterial');P=g.geo('Position');I=g.geo('Incoming');T=val(g,'時刻',0.);d=V(g,g.n('ShaderNodeCameraData').outputs['View Distance'])
    p=g.sep(P);q=g.xyz(p[0],p[1],T*.9);h=g.noise(q,1.9,4,.6)*.10+g.noise(g.xyz(p[0]*.6,p[1],T*.5+9.),.42,3,.55)*.32
    b=g.n('ShaderNodeBump');g.put(b.inputs['Strength'],(d/-260.).exp()*.9+.10);b.inputs['Distance'].default_value=1.;g.put(b.inputs['Height'],h);N=b.outputs[0]
    pr=g.n('ShaderNodeBsdfPrincipled');J=g.attr('foam');sc=(p[2]*.45+.25).max(0.).min(1.)*(d/-120.).exp()
    deepc=(.004,.022,.040) if not dusk else (.006,.012,.026);foam=(J*1.5+g.noise(q,1.1,6,.72)*1.2-1.22).ss(0.,.30)*g.noise(q,5.,4,.7).ss(.35,.62)*.85
    g.put(pr.inputs['Base Color'],g.mixc(foam,deepc,(.80,.86,.90) if not dusk else (.62,.52,.50)));g.put(pr.inputs['Roughness'],(1.-(d/-500.).exp())*.20+foam*.6+.05);pr.inputs['IOR'].default_value=1.333;g.put(pr.inputs['Normal'],N)
    g.put(pr.inputs['Emission Color'],(.02,.30,.36) if not dusk else (.02,.07,.10));g.put(pr.inputs['Emission Strength'],sc*(.55 if not dusk else .35))
    hz=1.-(d/-5200.).exp();top=g.mixs(hz*.85,pr.outputs[0],g.emis((.50,.66,.80) if not dusk else (.50,.23,.17),1. if not dusk else .26))
    # 水の中から見上げた面: 真上だけ空が見える(スネルの窓)
    cs=g.vm('DOT_PRODUCT',I,N).abs();w=cs.ss(.58,.76);dr=g.vm('SCALE',I,-1.);sp=g.vm('DOT_PRODUCT',dr,SUN).max(0.);col,cz,_=inscatter(g);sun=(sp**26)*2.6+(sp**200)*9.
    ry=rays(g,T,cz);sky=g.xyz(w*(sun*.95+.30),w*(sun+.80),w*(sun*.95+1.0));und=g.emis(g.vm('ADD',g.vm('ADD',col,ry),g.vm('SCALE',sky,(d/-VIS*1.6).exp())))
    nt.links.new(g.mixs(cz.lt(0.),top,und),o.inputs[0]);return m
def mat_dome():
    m=bpy.data.materials.new('水の奥');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();g=G(nt);o=g.n('ShaderNodeOutputMaterial');T=val(g,'時刻',0.);col,cz,d=inscatter(g);e=g.vm('ADD',col,rays(g,T,cz));nt.links.new(g.emis(e),o.inputs[0]);return m
v,J=M.surface(0,0,0.);mesh('海面',v,M.faces(),mat_sea(False),C,smooth=True,attrs={'foam':J});bpy.data.objects['海面'].data.materials.append(mat_sea(True))
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=13000);o=bpy.context.object;o.name='水の奥';o.data.materials.append(mat_dome());[c.objects.unlink(o) for c in o.users_collection];C.objects.link(o)
def sky(n,el,rot,st,dust):
    w=bpy.data.worlds.new(n);w.use_nodes=True;w.use_fake_user=True;nt=w.node_tree;b=nt.nodes['Background'] if 'Background' in nt.nodes else nt.nodes.new('ShaderNodeBackground');s=nt.nodes.new('ShaderNodeTexSky');s.sky_type='MULTIPLE_SCATTERING';s.sun_disc=False;s.sun_elevation=math.radians(el);s.sun_rotation=math.radians(rot);s.aerosol_density=dust;s.altitude=5
    g=G(nt);dn=g.n('ShaderNodeTexCoord').outputs['Generated'];q=g.sep(dn);z=q[2].max(.03);c=g.noise(g.xyz(q[0]/z,q[1]/z*1.7,3.),.42 if el>20 else .30,9,.62).ss(.50,.80)*q[2].ss(.02,.22);cc=(1.,1.,1.) if el>20 else (.95,.42,.26)
    k=1/st;nt.links.new(g.mixc(c*.75,s.outputs[0],tuple(x*k*(.95 if el>20 else .34) for x in cc)),b.inputs[0]);b.inputs[1].default_value=st;return w
S.world=sky('空_昼',48,-90,.11,1.2);sky('空_夕',2.6,-90,.052,2.0)
for n,e,c,el in(('太陽_昼',4.2,(1.,.95,.86),42),('太陽_夕',1.1,(1.,.50,.22),4.5)):
    l=bpy.data.lights.new(n,'SUN');l.energy=e;l.color=c;l.angle=.02;l.use_shadow=False;o=bpy.data.objects.new(n,l);r=math.radians(el);o.rotation_euler=Vector((-math.cos(r),.12 if "昼" in n else 0.,math.sin(r))).to_track_quat('Z','Y').to_euler();C.objects.link(o);o.hide_render=o.hide_viewport='夕' in n
t=bpy.data.texts.new('波の計算.py');t.write(open(HERE+'/scripts_cine/seamesh.py',encoding='utf8').read())
save('海面')
