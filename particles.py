import numpy as np
from math import sin,cos,pi
from motion import TRACKS,ease,mix,phase,HARD_CUTS
def load(name):
    a=np.load(TRACKS/(name+'.npz'))['tracks']
    return {int(x[0,0]):x[:,1:] for x in np.split(a,np.flatnonzero(np.diff(a[:,0]))+1)}
lights=load('lights')
comets=load('comets')
def follow(table,t):
    # Keep particle identities. Positions between two observations follow endpoint velocities.
    i=int(t)
    if i not in table:return None
    a=table[i]
    if t==i or i+1 in HARD_CUTS or i+1 not in table:
        return a[:,1:8].copy(),np.ones(len(a),'f'),a[:,0].astype(int)
    b=table[i+1]
    k,ia,ib=np.intersect1d(a[:,0],b[:,0],return_indices=True)
    qa=a[ia];qb=b[ib]
    q=(qa+qb)*.5
    q[:,1:3]+=(qa[:,8:10]-qb[:,8:10])*.11
    if table is lights:q[:,7]=np.maximum(qa[:,7],qb[:,7])
    da=np.delete(a,ia,axis=0)
    db=np.delete(b,ib,axis=0)
    da[:,1:3]+=da[:,8:10]*.36
    db[:,1:3]-=db[:,8:10]*.33
    out=np.concatenate((q,da,db))
    w=np.ones(len(out),'f')
    w[len(q):]=.47
    return out[:,1:8],w,out[:,0].astype(int)
_rng=np.random.default_rng(189)
# A persistent pool for the moving emitters. IDs index a fixed local particle constellation.
seeds=_rng.standard_normal((256,180,5)).astype('f')
stars=_rng.random((5,6400),dtype='f')
def particles(f):
    chunks=[]
    t=phase(f)
    def add(x,y,w,h,a,r,g,b,kind):
        chunks.append(np.stack(np.broadcast_arrays(x,y,w,h,a,r,g,b,kind),axis=-1).reshape(-1,9))
    if 1957<=t<2589 or 4103<=f<4179 or 2624<=f<3489:
        fire=2624<=f<3489
        u,v,z,h,r=stars[:,:6400 if fire else 2450]
        depth=(v-.0038*t)%1.0
        d=.043/(.036+depth)
        ang=.004*t+sin(t*.037)*.33
        x=(z-.5)*d*5.1
        y=(h-.5)*d*4
        x,y=x*cos(ang)-y*sin(ang),x*sin(ang)+y*cos(ang)
        radius=(.00136+.0058*d)*(.66+.93*r)
        a=np.arctan2(y,x)+.41*sin(.038*t)
        gain=np.minimum(1.,d*1.8)*(.2+.77*r)
        if fire:
            add(x,y,radius*(1.68+3*d),radius,a,gain*1.52,gain*.97,gain*.88,0)
        else:
            add(x,y,radius*(1.8+2*d),radius,a,gain*.34,gain*.69,gain*.79,0)
    hit=follow(lights,min(4067,f) if 4044<=f<4069 else t)
    if hit is not None:
        values,weight,ids=hit
        x,y,r,red,g,b,v=values.T
        q=np.where(v>=499,.85,np.clip(v/81,.51,.94))*weight
        q*=np.clip((r+1)/7,.5,1.)
        q[(r>=26)&(v<499)]*=.95
        x=(x-319.5)/360;y=(y-179.5)/360;r=np.minimum(r,78)/360
        a=(red+g+b)/3
        rgb=[np.clip((a+(c-a)*1.28)/255,0,1)*q for c in (red,g,b)]
        add(x,y,r,r,0.,*rgb,1)
        for k in np.where((a>220)&(r>.046)&(np.abs(red-b)<20))[0][:6]:
            u,w=stars[:2,(ids[k]*29)%6200:][:,:26]
            an=u*6.283+.12*t
            d=r[k]*(.74+.34*np.sin(.23*t+u*98))
            rad=(.115+.25*w)*r[k]
            gain=weight[k]
            add(x[k]+np.cos(an)*d,y[k]+np.sin(an)*d,rad,rad,0,(.33+.22*np.cos(u*32))*gain,(.31+.24*np.cos(u*61))*gain,(.44+.11*w)*gain,1)
    hit=follow(comets,f)
    if hit is not None and not (2894<=f<2925 or 3177<=f<3216):
        val,weight,ids=hit
        x,y,sx,sy,phi,h,energy=val.T[:,:,None]
        u,v,w,k,l=seeds[ids%256].transpose(2,0,1)
        P=phi+.017*np.sin(f*.39+k)
        A=(u+.28*np.sin(.31*f+k*4))*sx
        B=(v+.30*np.cos(.27*f+l*4))*sy
        px=x+A*np.cos(P)-B*np.sin(P)
        py=y+A*np.sin(P)+B*np.cos(P)
        size=.0014+.0027*np.abs(w)+.0023*h
        intensity=np.clip(energy/77,.14,1.92)*weight[:,None]*(.76+.28*np.cos(.54*f+u*4))
        add(px,py,size,size*.68,P,intensity*.37,intensity*(.055+.146*h),intensity*(.009+.006*h),2)
        add(px+.008*l,py+.009*k,size*.42,size*.43,P,intensity*.54,intensity*(.1+.246*h),intensity*.015,2)
        add(px+.017*l,py+.017*k,size*.62,size*.61,P,intensity*.34,intensity*(.095+.29*h),intensity*.025,2)
        add(x,y,sx*1.95,sy*1.83,phi,.57*intensity[:,:1],.245*h*intensity[:,:1],.008,2)
    if 4181<=f<=4269:
        q=(f-4182)/30.
        u,v,z,h,w=stars[:,:2500]
        a=(np.floor(u*23)+v+.55*np.sin(z*3)+q*q*1.33*w)*2*np.pi/23+q*.45
        rad=(.034+.075*ease(f,4181,4200)+.115*q+.077*q*q)*(.64+.65*h+.14*np.sin(q*3+v*11))
        r=(.0006+.031*w**4)*(.88+.22*np.sin(9*u))*(1-ease(f,4206,4272)*.75)
        g=ease(f,4279,4199)*(.39+.28*z)*np.minimum(1.,(2.2/(q+.2))**2)
        add(rad*np.cos(a),rad*np.sin(a),r,r,0,g*(.55+.43*np.cos(u*353)),g*(.67+.33*np.sin(h*462)),g*(.71+.29*np.sin(u*158)),1)
    return np.concatenate(chunks).astype('f') if chunks else np.empty((0,9),'f')
