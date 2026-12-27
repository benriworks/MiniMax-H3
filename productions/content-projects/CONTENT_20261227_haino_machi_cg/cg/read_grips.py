"""Measure the new wrist-local hand meshes before seating them on diegetic objects."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dexterity import *

def pose4(bones):
    # Open the hand around the binding. Curl all four distal joints towards the
    # thumb. Keep the change in flexion continuous through release at the ear.
    from mathutils import Euler
    clock=np.arange(1,len(bones)+1)
    fresh=bones.copy()
    for j,chain in enumerate(fresh):
        t=clock[j]
        gate=ease(t,42,51)*(1.-ease(t,82,104))
        take=ease(t,51,63)*(1-ease(t,75,88))
        cradle=ease(t,37.,44.)*(1.-ease(t,47.,51.))
        gate=max(gate,cradle)
        release=ease(t,73,85)*(1-ease(t,87,108))
        for i in range(5):
            values=(
                (13+13*take,18+19*take,11+13*take),
                (16+12*take,21+21*take,16+11*take),
                (23+9*take,28+19*take,19+9*take),
                (28+9*take,35+16*take,23+6*take),
                (21+14*take,19+6*take,17+9*take))[i]
            for k,d in enumerate(values):
                rot=Matrix(chain[i,k]).to_quaternion()
                if i==4:
                    yz=[(-17-11*take,16.-7.*take),(-11.,-12.-8*take),(0.,-12.-3*take)][k]
                else:
                    yz=(0.,(1.-i)*(4.6-1.7*take)) if k==0 else (.0,.0)
                curl=(31.,41.,28.)[k] if i<4 else (7.,6.,12.)[k]
                target=Euler(deg((d-5.*release+cradle*curl,*yz))).to_quaternion()
                chain[i,k,:3,:3]=np.array(rot.slerp(target,gate).to_matrix())
    return fresh

def settling(bones):
    # The hanging hand relaxes from the support on the knee. The thumb
    # lies at an angle to the index finger instead of curling under the wrist.
    from mathutils import Euler
    for i,frame in enumerate(bones,1):
        take=ease(i,45.,65.)
        for j,(u,v,w) in enumerate([(19.,8.,-8.),(14.,6.,13.),(12.,0.,14.)]):
            q=Matrix(frame[4,j]).to_quaternion()
            target=Euler(deg((u,v,w))).to_quaternion()
            frame[4,j,:3,:3]=np.array(q.slerp(target,take).to_matrix())
        for finger in range(1,4):
            for k,d in enumerate([2.,5.,2.2]):
                frame[finger,k,:3,:3]=frame[finger,k,:3,:3]@np.array(Euler(deg((take*finger*d*.41,.0,.0))).to_matrix())
    return bones

def run(n,tag):
    d=np.load(DATA/f'cloth_{n:02d}_{tag}.npz')
    vertices=[];regions=[];forms=[];quads=[]
    for j,side in enumerate((-1,1)):
        b=d['bones'][:,j].copy()
        if n==4 and j==0:b=pose4(b)
        if n==4 and j==1:b=settling(b)
        v,fs,ms,tags=sculpt(n,side,b,n not in (13,16,18,19,22,24))
        vertices.append(v.astype(np.float32));regions.append(tags);forms.append(b)
        triangles=np.int32([[f[0],f[k-1],f[k]] for f in fs for k in range(2,len(f))])
        quads.append(triangles)
        print('GRIP',n,side,v.shape,triangles.shape,flush=True)
    np.savez_compressed(DATA/f'grasps_{n:02d}_{tag}.npz',v=vertices,region=regions,
                        triangles=quads,bones=forms,sha=d['sha'])

if __name__=='__main__':
    for word in sys.argv[sys.argv.index('--')+1:]:
        n,tag=word.split(':');run(int(n),tag)
