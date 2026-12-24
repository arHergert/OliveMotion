"""0-5: Ball huepft ueber plattgedrueckte Buchstaben, jeder Treffer laesst einen hochfedern."""
from motion import *
from common import *
FL=930; HITS=[1,1.75,2.5,3,3.5,4]; LW=272; GX=20; X0=(W-6*LW-5*GX)/2; SLAB=130; R1=62
cxs=[X0+i*(LW+GX)+LW/2 for i in range(6)]
def lh(i,b):
    t=(b-HITS[i])*SPB
    if t<0:
        # tiny anticipation
        return SLAB
    base=SLAB-85*math.exp(-t*30)*(1-math.exp(-t*200)) if t<.05 else None
    s=spring(max(0,t-.03),13,6.6)
    h=mix(SLAB-70*cl(t/.03),690,s)
    k=(b-4)*SPB-.02*(5-i)
    if k>0 and i<5: h-=95*wob(k,17,6)
    return max(20,h)
def s1ball(b):
    land=FL-SLAB-R1
    if b<1: t=b; return cxs[0]-90*(1-t),land-1000*(1-t*t)
    for i in range(5):
        if b<HITS[i+1]:
            d=HITS[i+1]-HITS[i]; u=(b-HITS[i])/d; ap=(130+600*d)/.72
            return mix(cxs[i],cxs[i+1],u),land-ap*4*u*(1-u)*.72
    u=b-4; return mix(cxs[5],960,eio(u)),land-3000*u
def s1(cv,b):
    cv.clear(skia.Color(*rgb('pink')))
    cam=1250*ei(seg(b,4.12,4.8))
    if b<4.85:
        cv.save(); cv.translate(0,cam)
        cv.drawRect(skia.Rect.MakeXYWH(-10,FL,W+20,1400),P('blue'))
        for i,hb in enumerate(HITS):
            t=(b-hb)/.55
            if 0<t<1:
                for k in range(7):
                    a=math.pi*(1.08+.84*k/6); r0=70+170*eo(t); r1=r0+70*(1-t)
                    y=FL-SLAB
                    cv.drawLine(cxs[i]+r0*math.cos(a),y+r0*.7*math.sin(a),cxs[i]+r1*math.cos(a),y+r1*.7*math.sin(a),P('white',1,9*(1-t)+.1))
        for i,c in enumerate('CLAUDE'):
            h=lh(i,b); w=LW*(1+.10*cl((SLAB-h)/90))
            box(cv,LET[c][0],cxs[i]-w/2,FL-h-1,w,h+3,P('blue'))
        cv.restore()
    if b<4.6:
        x,y=s1ball(b); x2,y2=s1ball(b+.01); vx,vy=(x2-x),(y2-y); sp=math.hypot(vx,vy)
        st=1+min(.5,sp/42); a=math.degrees(math.atan2(vy,vx))
        near=min([abs(b-h) for h in HITS]); q=cl(1-near/.07)
        if q>0: ball(cv,x,y+26*q,R1,1+.45*q,1-.42*q)
        else: ball(cv,x,y,R1,st,1/st,a)
    else:
        u=seg(b,4.62,5); y=mix(-420,540,u**1.6); ball(cv,960,y,228*mix(.85,1,u),.86,1.2)


def draw(c, b, S): s1(c, b)
