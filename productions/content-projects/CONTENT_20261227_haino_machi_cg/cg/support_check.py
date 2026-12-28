"""Sanity checks on the two small Windows extensions used by the camera fit."""
from build_flow import compile_solver
from brace_contacts import planes
import itertools
import ctypes
import numpy as np

def contacts():
    compile_solver("contacts")
    box=np.array(list(itertools.product([-1.,1.],repeat=3)),dtype='f')
    shapes=np.stack([box,box+[3.,0.,0.],box+[1.,0.,0.],box+[0.,0.,-2.]])
    pairs=np.array([[0,1],[1,0],[0,2],[2,0],[0,3],[3,0]])
    result=planes(shapes,pairs,steps=164)
    assert np.allclose(result[:,3],[1.,1.,-1.,-1.,0.,0.],atol=.0005),result
    assert np.allclose(result,planes(shapes,pairs,result[:,:3],steps=164),atol=.0005)
    print("Faces",result[:,3].round(4))

def cover():
    fn=ctypes.CDLL(str(compile_solver("silhouette"))).paint
    p=ctypes.c_void_p;i=ctypes.c_int
    fn.argtypes=[i,i,p,p,p,i,i,p,i,p]
    fn.restype=None
    depth=np.zeros((32,32),'f')
    img=np.zeros((32,32),'uint8')
    camera=np.eye(4,dtype='f')
    camera[3]=[0.,0.,1.,0.]
    tri=np.array([[0,1,2],[0,2,3]],'i')
    def draw(index,z):
        v=np.array([[-.5,-.5,1.],[.5,-.5,1.],[.5,.5,1.],[-.5,.5,1.]],'f')*np.float32(z)
        fn(32,32,depth.ctypes.data,img.ctypes.data,camera.ctypes.data,index,len(v),v.ctypes.data,len(tri),tri.ctypes.data)
    for item,z in [(1,2.),(2,1.),(3,4.),(4,-1.)]:draw(item,z)
    assert (img[8:24,8:24]==2).all() and np.count_nonzero(img)==256
    assert np.allclose(depth,(img==2).astype('f'))
    print("Coverage",np.count_nonzero(img))

if __name__=='__main__':
    contacts()
    cover()
