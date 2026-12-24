"""28-32: Punkt landet als Satzpunkt, Name und Zeilen federn ein."""
from motion import *
from common import *
CAP=498; EX,EY=160,640; RP=52
_w=[LET[c][1] for c in 'CLAUDE']
_f=font(INT,52); _q=[_f.measureText(s) for s in('Motion designer','Experience: 15 seconds','Available immediately')]
XC=(EX,EX+_q[0]+(1600-sum(_q))/2,EX+1600-_q[2])
def s8(cv,b):
    cv.clear(skia.Color(*rgb('pink'))); x=EX
    for i,c in enumerate('CLAUDE'):
        t=(b-28.05-.09*i)*SPB; h=CAP*spring(t,13,7); w=CAP*_w[i]
        if b>29: h-=26*wob((b-29)*SPB-.022*(5-i),18,7)
        if h>1: box(cv,LET[c][0],x,EY-h,w,h,P('blue'))
        x+=w+16
    px=x+RP+2; py=EY-RP
    u=seg(b,28,29)
    if u<1:
        r=mix(150,RP,eo(u*1.5)); X=mix(960,px,eio(u) if u<.5 else eio(u)); Y=mix(540,py,u*u*u) -700*4*u*(1-u)*.62; ball(cv,X,Y,r,1-.12*u,1+.14*u)
    else:
        t=(b-29)*SPB; q=.38*math.exp(-t*10)*math.cos(t*28); ball(cv,px,EY-RP*(1-q),RP,1+q,1-q)
        t2=(b-29)/.5
        if t2<1:
            for k in range(6):
                a=math.pi*(1.05+.9*k/5); r0=60+90*eo(t2); r1=r0+50*(1-t2); cv.drawLine(px+r0*math.cos(a),EY+r0*math.sin(a),px+r1*math.cos(a),EY+r1*math.sin(a),P('white',1,9*(1-t2)+.1))
    f=font(INT,52)
    for i,s in enumerate(('Motion designer','Experience: 15 seconds','Available immediately')):
        k=eo5(seg(b,28.6+.4*i,29.5+.4*i)); y=762; XX=XC[i]
        if k<=0: continue
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,y-56,W,y+20)); cv.drawString(s,XX,y+90*(1-k),f,P('ink')); cv.restore()


def draw(c, b, S): s8(c, b + 28)
