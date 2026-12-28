"""Transform animation. Units are screen heights and radians. Time is in 30 Hz score ticks."""
import numpy as np
from pathlib import Path
from math import sin,cos,pi,exp
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
TRACKS=ROOT/'tracks'
CUES=np.loadtxt(TRACKS/'cues.csv',delimiter=',')
BEAMS=np.loadtxt(TRACKS/'beams.csv',delimiter=',')
RIG=np.loadtxt(TRACKS/'armillary.csv',delimiter=',')

def _stabilize_rail(samples):
    """Fit each 30 Hz ribbon cross section once, before subframe interpolation."""
    if len(samples)<3:
        return samples
    # A centered quadratic follows acceleration through turns without a time lag.
    t=np.arange(-15,16)
    index=np.arange(len(samples))[:,None]+t
    window=np.exp(-.5*(t/3.5)**2)*((index>=0)&(index<len(samples)))
    index=index.clip(0,len(samples)-1)
    basis=np.column_stack((np.ones_like(t),t,t*t))
    values=samples[index]
    confidence=np.ones(len(samples))
    for _ in range(4):
        weighted=basis.T*(window*confidence[index])[:,None,:]
        fit=np.linalg.solve(weighted@basis,weighted@values)[:,0,:]
        # Gate occlusions can corrupt several coefficients together. Downweight
        # the whole observation when the joint residual exceeds ~0.05 radians.
        error=np.sum((samples-fit)**2,axis=1)
        confidence=(1+error/.05**2)**-2
    return fit

def _stabilize_gates(samples):
    # The nearest gate changes every 16.875 ticks. Its measured center also
    # drives the long supports, which must stay continuous across handoffs.
    t=np.arange(-14,15)
    kernel=np.exp(-.5*(t/3.5)**2)
    padded=np.pad(samples,((14,14),(0,0)),mode='edge')
    return np.column_stack([np.convolve(col,kernel/kernel.sum(),'valid') for col in padded.T])

RAIL=_stabilize_rail(np.loadtxt(TRACKS/'rail.csv',delimiter=','))
GATES=_stabilize_gates(np.loadtxt(TRACKS/'gates.csv',delimiter=','))

FPS=60
N=8762
HARD_CUTS={322,628,629,630,631,699,1284,1884,1913,1914,1915,1916,1917,1918,1919,1957,2216,2254,2517,2554,2589,2590,2597,2606,2614,2624,2894,2924,3177,3213,3507,3766,3804,4069,4103,4175,4182}
def ease(x,a,b):
    k=min(1,max(0,(x-a)/(b-a)))
    return k*k*(3-2*k)
def mix(a,b,k):return a+(b-a)*k
def keys(f,rows):
    d=np.asarray(rows)
    return np.array([np.interp(f,d[:,0],y) for y in d.T[1:]])
def at(data,t):
    t=min(max(t,0),len(data)-1)
    i=int(t);d=t-i
    if d==0:return data[i]
    a,b,c,e=data[max(0,i-1)],data[i],data[i+1],data[min(len(data)-1,i+2)]
    return b+.5*d*(c-a+d*(2*a-5*b+4*c-e+d*(3*(b-c)+e-a)))
def cue(f):
    i=int(f)
    if f==i or i+1 in HARD_CUTS or i>=4380:return CUES[i]
    u,v=CUES[i].copy(),CUES[i+1].copy()
    if 2624<=f<3490:
        a=u[4:].reshape(2,3);b=v[4:].reshape(2,3)
        if np.linalg.norm(a[:,:2]-b[:,:2])>np.linalg.norm(a[:,:2]-b[::-1,:2]):b[:]=b[::-1].copy()
        for j in range(2):
            if np.linalg.norm(a[j,:2]-b[j,:2])>.36:b[j,:2]=a[j,:2]
    return mix(u,v,.5)
def phase(f):return f-1550 if 3507<=f<4103 else f
def rot(x=0,y=0,z=0):
    a,b=cos(x),sin(x)
    c,d=cos(y),sin(y)
    e,g=cos(z),sin(z)
    return np.array([[c*e,b*d*e-a*g,b*g+a*d*e],[c*g,b*d*g+a*e,a*d*g-b*e],[-d,b*c,a*c]])
# The stacking tunnel turns edge on, then recedes again.
def camera(f):
    if 1284<=f<1459 or 1705<=f<1884:
        a,b=(1295,1448) if f<1500 else (1735,1860)
        i=min(b,max(a,int(f)))
        return mix(np.median(CUES[i-2:i+3,4:6],axis=0),np.median(CUES[i-1:i+4,4:6],axis=0),f-int(f))
    return np.zeros(2)
PASSES=[1456.2,1464.6,1473.2,1481.6,1490.7,1499.2,1507.6,1516.1,1524.3,1532.4,1540.8,1548.6,1556.4,1564.2,1572.4,1580.5,1589.3,1599.5,1608.9,1618.,1626.9,1635.4,1644.,1652.6,1661.2,1669.6,1678.,1686.,1693.6,1700.7,1708.5,1715.9,1723.4]
def rings(f):
    layers=[]
    def put(x,y,r,mat,color,blur=0.,lens=0.):
        layers.append([x,y,r,*mat[:,0],*mat[:,1],*color,blur,lens])
    if 1268<=f<1884:
        t=f-1284
        glow=ease(f,1283,1290)*(1-ease(f,1441,1453))+ease(f,1700,1742)
        a=t*.02911+.117
        for j in range(3):
            r=[.785,.483,.290][j]
            g=[.39,.125,.098][j]*ease(f,1282,1292)
            put(0,0,r,rot(z=a*[1,-.49,.35][j]),np.array([.70,.71,1.])*g,2.94)
        if f<1297:put(0,0,.453,rot(z=-.0017*max(0,f-1286)),np.ones(3)*ease(f,1297,1294),.0)
        if f>=1284 and (f<1466 or f>1690):
            point=camera(f)
            if f>=1690:point=point+np.array([-.14,.08])*ease(f,1742,1712)
            a=np.arctan2(point[1],point[0])
            ct=min(1.,np.linalg.norm(point)*1.63)
            tilt=ct*.71
            # Incoming rings fly towards the viewer. The outbound section reverses the dolly.
            u=(f-1309.65)/8.435 if f<1466 else (1864.15-f)/8.435
            # Slightly nonuniform spacing at the turns
            u+=ct*(.35 if f<1466 else .18)
            alpha=ease(f,1284,1298)*ease(f,1466,1441) if f<1466 else ease(f,1705,1739)
            for j in range(17):
                z=j-u%1
                r=.747/max(.25,z)
                r*=1.-.11*ct
                x,y=point*(1.-r/.455)
                spin=-.030*(f-1313)-pi/6 if f<1466 else -.000059*(1884-f)**2-.00382*(1884-f)-.024+pi/2
                spin+=.025*ct*(j-1)
                trans=rot(z=a)@rot(y=tilt)@rot(z=-a+spin)
                if f>1690:trans[:,0]*=-1
                bright=alpha*ease(r,1.56,.78)*ease(r,.029,.175)
                if f<1466:bright*=ease(f,1467-j*1.49,1458-j*1.49)
                else:bright*=ease(f,1700+j*1.35,1716+j*1.35)
                if bright>.005:
                    depth=ease(r,.32,.74)
                    for step in ((0,-1,1,-2,2) if r>.36 else (0,)):
                        dr=r*(1+.037*step*depth)
                        x,y=point*(1.-dr/.386)
                        g=[1.-.62*depth,.203*depth,.107*depth][abs(step)]
                        if g<.001:continue
                        put(x,y,dr,trans,np.array([.8,.96,1.])*bright*g,.75+1.49*depth,.68)
        if 1443<=f<1742:
            # A train of discs. Each key is a centre crossing rather than a separate random disc.
            angle,space,flat=keys(f,[(1443,125,.385,.89),(1457,107,.588,.85),(1474,75,.89,.67),(1491,43,.99,.57),(1508,18,1.07,.49),(1517,-9,1.10,.47),(1535,-68,1.15,.38),(1550,-101,1.29,.33),(1570,-142,1.38,.20),(1590,-171,1.43,.085),(1610,-212,1.33,.18),(1625,-238,1.28,.25),(1643,-277,1.22,.35),(1660,-309,1.16,.44),(1678,-345,1.03,.53),(1695,-370,.86,.62),(1710,-392,.65,.72),(1738,-403,.21,.86)])
            a=angle*pi/180
            u=np.interp(f,PASSES,np.arange(len(PASSES)))
            if f<PASSES[0]:u=(f-PASSES[0])/8.5
            if f>PASSES[-1]:u=len(PASSES)-1+(f-PASSES[-1])/7.6
            gain=ease(f,1443,1456)*ease(f,1742,1720)*(.85-.56*ease(f,1459,1590)*ease(f,1722,1590))
            for j in range(-2,4):
                off=j-u%1
                dep=1+off*flat*.46
                if dep<.30:continue
                pos=off*space/dep
                radius=.416/dep
                if abs(pos)>1.25+radius:continue
                spin=.035*t+int(j-np.floor(u))*.13
                mat=rot(z=a)@rot(y=np.arccos(flat))@rot(z=-a+spin)
                for k in range(-2,3):
                    p=pos+.011*k*space
                    put(p*cos(a),p*sin(a),radius,mat@rot(z=k*.015),
                        np.array([.74,.71,1.])*gain*[.40,.22,.08][abs(k)],.8+.59*abs(k),.52)
    if 2624<=f<3492:
        row=at(RIG,f-2624)
        r,x,y,lens=row[:4]
        left,_,right=np.linalg.svd(row[4:].reshape(3,3))
        M=left@right
        sym=([12,22,16] if f<2910 else [9,13,13] if f<3197 else [11,5,3])
        fade=.98*ease(f,2623,2632)*ease(f,3487,3460)
        fade*=1.-.94*(ease(f,2893,2897)*ease(f,2928,2920)+ease(f,3176,3181)*ease(f,3218,3207))
        for j in range(3):
            a=M[j];b=M[(j+1)%3]
            flip=sym[j]>=12
            theta=(sym[j]%12)*pi/6
            axes=np.stack([a,b,np.cross(a,b)],1)@rot(z=theta)
            if flip:axes[:,0]*=-1
            strength=.36+.61*abs(axes[2,2])**.65
            # Camera is off-axis. Center lies at the origin of all three projected planes.
            axes[0,:2]-=x*lens*axes[2,:2]
            axes[1,:2]-=y*lens*axes[2,:2]
            for k in (0,-1,1):
                m=axes@rot(z=.013*k)
                g=[.72,.149][abs(k)]
                put(x,y,r,m,np.array([1.,.86,.825])*g*fade*strength,.36+abs(k)*1.46,lens)
    return np.asarray(layers,dtype='f')
