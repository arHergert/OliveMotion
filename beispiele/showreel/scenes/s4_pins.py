"""13-17: Flacher Ball wird Kugel, huepft ueber ein Feld aus Bloecken, jeder Aufprall schickt eine Farbwelle los."""
from motion import *
from common import *
from motion.pins import N as NG, gx, gz, render, project
from motion.particles import np
from motion.layer import over
from scenes.s5_runner import headpos
FOC = 1500.; RW = 1.6
def yawpitch(b):
    e=eio(seg(b,13.05,14.6)); yaw=mix(0,40,e)+5*(b-13.05 if b>13.05 else 0)*e; pit=mix(0,40,eio(seg(b,13.05,14.3))); pit=mix(pit,9,eio(seg(b,15.7,17))); dist=mix(FOC*RW/RB,21,eio(seg(b,13.0,14.3)))
    return D(yaw),D(pit),dist
def camera(b):
    yaw,pit,dist=yawpitch(b); e=eio(seg(b,13.1,14.4)); z=mix(0,4.6*(b-14 if b>14 else 0),1)
    tgt=np.array([0,mix(12,1.2+1.8*eio(seg(b,15.7,17)),e),z])
    off=np.array([-math.sin(yaw)*math.cos(pit),math.sin(pit),-math.cos(yaw)*math.cos(pit)])*dist
    pos=tgt+off; f=-off/dist; r=np.cross([0,1,0],f); r/=np.linalg.norm(r); u=np.cross(f,r); return pos,r,u,f
def ball3(b):
    if b<14: u=b-13; return np.array([0,12-(12-RW)*u*u,0.]),u
    if b<16: k=int(b); u=b-k; return np.array([0,RW+6.4*4*u*(1-u),4.6*(b-14)]),abs(2*u-1)
    pos,r,uu,f=camera(17); hx,hy=headpos(17.0); d=FOC*RW/HR; end=pos+d*(f+r*(hx-960)/FOC+uu*(540-hy)/FOC)
    u=b-16; s=np.array([0,RW,9.2]); return s+(end-s)*u+np.array([0,3.2*4*u*(1-u),0]),1-u
RN=np.random.default_rng(3).random((NG,NG))
def field(b):
    h=.16*RN+.12*np.sin(gx*.5+b*2)*np.sin(gz*.45-b*1.6); col=np.broadcast_to(lin(rgb('yellow')),(NG,NG,3)).copy()
    for k,cn in((14,'pink'),(15,'blue'),(16,'sky')):
        t=b-k
        if t<=0: continue
        d=np.hypot(gx,gz-4.6*(k-14)); fr=11.5*t+1.; h=h+4.4*eio(seg(t,.0,.26))*np.exp(-((d-fr)/1.5)**2)*math.exp(-t*1.3)-1.5*np.exp(-(d/2.4)**2)*math.exp(-t*5)
        m=np.clip((fr-d+RN*1.5)/1.2,0,1)[...,None]; col=col*(1-m)+lin(rgb(cn))*m
    return h.astype(np.float32),col.astype(np.float32)

def ballpos(b):
    bp, v = ball3(b); near = min(abs(b - q) for q in (14, 15, 16)); q = cl(1 - near / .09)
    st = 1 + .16 * v * (1 - q) * seg(b, 13.2, 13.6) * (1 - seg(b, 16.5, 16.95)); sx = (1 / math.sqrt(st)) * (1 + .22 * q); sy = st * (1 - .28 * q)
    return (bp[0], bp[1] - RW * .28 * q, bp[2]), (RW * sx, RW * sy, RW * sx)
def frame(S):
    g = lambda f: lambda b: f(max(13, min(16.9999, b + 13)))
    img = render(S, g(camera), g(ballpos), g(field), FOC, 'yellow', 'tomato')
    b = S.b + 13; k = seg(b, 13.0, 13.45)
    if k < 1:                                                # flach -> schattiert ueberblenden, gleiche Silhouette
        X, Y, z = project(ball3(b)[0], camera(b), FOC, W, H)
        def flat(c): bg(c, 'yellow'); ball(c, X, Y, FOC * RW / z * 1.012)
        img = over(img, S, flat, 1 - k)
    return img
