"""Guide shoe roll from the flexion plane of the knee, including the floor slide.

The camera does not determine a unique twist. The foot should turn with
the thigh and shin; a correct screen position alone can turn the shoe
sole towards the audience instead of towards the back wall.
"""
from brace_fit import T,array,tf,unit,square
from brace_contacts import D
import numpy as np

class Roll:
    def __init__(self,H,planned,X,curve,time):
        prev=np.load(D/'balance_fit_step4.npz')
        self.hip=H
        self.aim=array(np.deg2rad(curve([[1,24],[12,22],[23,24],[34,36],[42,43],[49,49],[55,52],[64,54],[73,56],[84,55],[240,55]]))[:,0])
        self.slide=array(np.interp(time,[1,26,35,43,52,60,72,84,240],[.13,.37,.74,1.,1.,1.,.81,.41,.41]))
        self.left=array(np.interp(time,[1,29,43,52,63,76,84,240],[.31,.4,.65,.72,.59,.08,.0,.0]))
        k=array(prev['knee'])
        p=array(prev['feet'][:,:,:3,3]*1e3)
        axis,plane,up=self.axes(k,p)
        angle=self.aim[:,None]
        y=plane[:,1]*angle.cos()+up[:,1]*angle.sin()
        z=T.linalg.cross(axis[:,1],y)
        right=T.stack([axis[:,1],y,z],-1)
        right[83:]=right[83:120].mean(0)
        a,b,c=T.linalg.svd(right)
        right=a@c
        assert T.linalg.det(right).min()>.999
        self.baseline=planned.clone()
        self.baseline[:,1]=right
        with T.no_grad():
            X.data[:]=array(prev['controls'])
            X.data[:,1,2:5]=0.
    def axes(self,k,p):
        # x is the flexion axis. The shin projects to the local YZ plane.
        up=unit(k-p)
        axis=unit(T.linalg.cross(self.hip-k,up))
        return axis,T.linalg.cross(up,axis),up
    def loss(self,k,p,q,local):
        x,y,z=self.axes(k,p)
        lat=q[:,:,:,0]
        dot=(lat*x).sum(-1)
        L=square(tf.relu(.936-dot[:,1]))*17762.+square(tf.relu(.867-dot[:,0]))*7802.
        L+=square(tf.relu(.866-dot[:,1]))*94203.+square(tf.relu(.796-dot[:,0]))*46721.
        L+=square(tf.relu(local[:,:,0].abs()-.267))*9906.+square(tf.relu(local[:,:,0].abs()-.376))*46721.
        L+=square(tf.relu(.519-local[:,:,2]))*37029.+square(tf.relu(.419-local[:,:,2]))*156620.
        L+=square(tf.relu(-.44-local[:,:,1]))*17631.
        L+=square(local[:,1,1]-self.aim.sin())*2706.
        L+=square(local[:,1,2]-self.aim.cos())*1945.
        L+=square((q[:,1]-self.baseline[:,1]))*101.
        L+=square((q[:,0]-self.baseline[:,0]))*84.
        # The right foot changes support from heel to outside to toe.
        # Favour the instep and keep the leg low once she has rolled over.
        L+=square(tf.relu(q[:,1,1,2]+.179)*self.slide)*2353.
        L+=square(tf.relu(-q[:,1,2,1]-.168)*self.slide)*2622.
        L+=square((p[:,1,2]-70.)*self.slide)*.278
        # Keep the left boot flat on its final contact.
        L+=square(tf.relu(.954-q[:,0,2,2])*(1.-self.left))*5661.
        return L
