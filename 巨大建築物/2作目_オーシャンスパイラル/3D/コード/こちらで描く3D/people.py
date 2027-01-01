from human import *
"""人の形を、自分の描画用に書き出す(立つ姿・歩く姿)"""
s=reset(); out={}
W_=dict(el=(.128,-.03,.655),wr=(.120,.055,.535),el2=(-.128,.05,.655),wr2=(-.118,.02,.52),kn=(.052,.050,.285),an=(.055,-.02,.055),toe=(.058,.06,.018),kn2=(-.052,-.02,.28),an2=(-.055,-.155,.075),toe2=(-.058,-.095,.018))
for i,(h,kind,top,pants,sd,pose) in enumerate([(1.72,'man','#27323A','#1A2024',2,{}),(1.62,'woman','#6A4A3A','#22272C',3,{}),(1.76,'man','#4A5560','#2A2E34',5,W_),(1.60,'woman','#7A6A5A','#2A2A30',7,W_),(1.70,'man','#3A2E28','#20242A',9,dict(head=(0,-.004,.925)))]):
    n0=set(bpy.data.objects.keys())
    try: human((0,0,0),h,0,kind,top,pants,seed=sd,name=f'p{i}',pose=pose)
    except Exception as e: print('だめ',i,e); human((0,0,0),h,0,kind,top,pants,seed=sd,name=f'p{i}')
    dg=bpy.context.evaluated_depsgraph_get(); V_=[];T_=[];C_=[];N_=[];o=0
    for ob in [x for x in bpy.data.objects if x.name not in n0 and x.type in('MESH','CURVE','SURFACE')]:
        e=ob.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); M=np.array(ob.matrix_world); v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3); mi=np.empty(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get('material_index',mi); nn=np.empty(len(me.vertices)*3); me.vertices.foreach_get('normal',nn); nn=nn.reshape(-1,3)@np.linalg.inv(M[:3,:3])
        cs=[]
        for m in(list(ob.data.materials) or [None]):
            c=(.3,.3,.3)
            if m and m.use_nodes:
                b=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED']
                if b: c=tuple(b[0].inputs['Base Color'].default_value[:3])
                for x in m.node_tree.nodes:
                    if x.type=='MIX' and x.data_type=='RGBA': c=tuple((p+q)/2 for p,q in zip(x.inputs['A'].default_value[:3] if hasattr(x.inputs['A'].default_value,'__len__') else x.inputs[6].default_value[:3],x.inputs['B'].default_value[:3] if hasattr(x.inputs['B'].default_value,'__len__') else x.inputs[7].default_value[:3]))
            cs.append(c)
        V_.append(v);T_.append(t+o);C_.append(np.array(cs,np.float32)[np.clip(mi,0,len(cs)-1)]);N_.append(nn);o+=len(v); e.to_mesh_clear()
    for ob in [x for x in bpy.data.objects if x.name not in n0]: bpy.data.objects.remove(ob,do_unlink=True)
    out.update({f'V{i}':np.concatenate(V_).astype(np.float32),f'T{i}':np.concatenate(T_).astype(np.int32),f'C{i}':np.concatenate(C_),f'N{i}':np.concatenate(N_).astype(np.float32)}); print(i,len(out[f'V{i}']),len(out[f'T{i}']),out[f'V{i}'].min(0).round(2),out[f'V{i}'].max(0).round(2),np.unique(out[f'C{i}'].round(2),axis=0)[:6].tolist())
np.savez('/home/claude/bl/lay/people.npz',**out); sys.stdout.flush(); os._exit(0)
