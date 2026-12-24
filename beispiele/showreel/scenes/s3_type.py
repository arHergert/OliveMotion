"""9-13: SQUASH/STRETCH mit gemeinsamer Wellenkante, dann ROLL mit Bowling. Endet als Ball mittig, r=RB."""
from motion import *
from common import *
FL3=900
SQ,ST=contours(unit('SQUASH','Anton-Regular',14)[0]),contours(unit('STRETCH','Anton-Regular',14)[0])
def rollx(b):
    x0=830.
    if b<11.75: return x0
    if b<12.1: return x0-46*math.sin(seg(b,11.75,12.1)*math.pi/2)
    u=(b-12.1)
    return x0-46+ (1150*u**1.5 if u<.5 else 1150*.5**1.5+ (u-.5)*1150*1.5*.5**.5)
def s3(cv,b):
    cv.clear(skia.Color(*rgb('yellow')))
    top,bot=36,940
    if b<11.25:
        keys=[(8.98,0.0),(9.0,.86),(9.75,.14),(10.35,.80),(10.8,.5)]
        s=.0
        cur=0.0
        for k,(b0,v) in enumerate(keys[1:]):
            if b>=b0: cur=mix(cur,v,spring((b-b0)*SPB,13,7))
        s=cur
        amp=.0+.20*math.sin(math.pi*seg(b,9.25,11.0))
        kill=ei(seg(b,10.85,11.2)); T0=mix(top,bot,kill)
        inn=eo5(seg(b,8.95,9.3))
        B0=bot
        def bd(x):
            w=amp*np.sin(x*5.2-(b-9)*4.4)
            f=np.clip(s+w,.03,.97); return T0+(B0-T0)*f
        g=11*(1-kill)
        def f1(c): 
            y1=bd(c[:,0]); return np.stack([60+1800*c[:,0],T0+(y1-g-T0)*c[:,1]],1)
        def f2(c):
            y0=bd(c[:,0])+g; return np.stack([60+1800*c[:,0],y0+(B0-y0)*c[:,1]],1)
        poly(cv,SQ,f1,P('blue')); poly(cv,ST,f2,P('green'))
    if b>=11.0:
        cx=rollx(b); cam=(cx-960)*eio(seg(b,12.15,12.95)) if b>12.15 else 0
        cv.save(); 
        dy=mix(0,540-(FL3-RB),eio(seg(b,12.3,13))); cv.translate(-cam,dy)
        cv.drawRect(skia.Rect.MakeXYWH(cam-50,FL3+dy*0,W+100,14),P('ink',1-seg(b,12.55,12.95)))
        LX=[(210,330,'R',None),(1120,270,'L',0),(1420,270,'L',1)]
        for x,w,ch,pin in LX:
            dl={'R':0,'L':.1+.1*(pin or 0)}[ch]
            h=620*spring((b-11.08-dl)*SPB,14,7)
            if h<=0: continue
            hit={0:12.29,1:12.40}.get(pin)
            tilt=0
            if ch=='R':
                tilt=-13*math.sin(math.pi*seg(b,11.85,12.4))
                cv.save(); cv.translate(x,FL3); cv.rotate(tilt); box(cv,LET[ch][0],0,-h,w,h,P('green')); cv.restore()
            else:
                u=max(0,b-hit); X=x+u*(2300 if pin else 1700); Y=FL3-u*(2400 if pin else 3300)+u*u*2600
                cv.save(); cv.translate(X+w/2,Y-h/2); cv.rotate(u*(520 if pin else 380)); box(cv,LET[ch][0],-w/2,-h/2,w,h,P('green' if not pin else 'blue')); cv.restore()
        # ball
        if b<11.5: y=mix(-420,FL3-RB,(seg(b,11.08,11.5))**2); sx,sy=.92,1.1
        else:
            t=(b-11.5)*SPB; q=.20*math.exp(-t*9)*math.cos(t*24) ; 
            if b>12.1: q=0
            sx,sy=1+q,1-q; y=FL3-RB*sy
        if b>=11.08:
            ball(cv,cx,y,RB,sx,sy)
            rot=(cx-830)/RB; a=1-seg(b,12.75,12.97)
            hl=skia.Path(); hl.addArc(skia.Rect.MakeXYWH(cx-RB*.74,y-RB*.74,RB*1.48,RB*1.48),math.degrees(rot)-150,48)
            cv.drawPath(hl,P('white',a*seg(b,11.5,11.7),20))
        if 12.29<b<12.8:
            t=(b-12.29)/.45
            if t<1:
                for k in range(9):
                    an=-1.3+2.6*k/8; r0=60+340*eo(t); r1=r0+110*(1-t)
                    cv.drawLine(1110+r0*math.cos(an),FL3-330+r0*math.sin(an),1110+r1*math.cos(an),FL3-330+r1*math.sin(an),P('white',1,14*(1-t)+.1))
        cv.restore()


def draw(c, b, S): s3(c, b + 9)
