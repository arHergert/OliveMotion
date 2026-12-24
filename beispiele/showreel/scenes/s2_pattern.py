"""5-9: Ball landet, zerfaellt in Viertelkreise, Kachelmuster dreht sich im Takt, Flutung in Gelb."""
from motion import *
from common import *
T=120
def quarter(cv,x,y,s,rad,ang,paint):
    cv.save(); cv.translate(x,y); cv.rotate(ang); h=T/2*s
    rr=skia.RRect(); rr.setRectRadii(skia.Rect.MakeLTRB(-h-.4,-h-.4,h+.4,h+.4),[skia.Point(rad*s,rad*s),skia.Point(0,0),skia.Point(0,0),skia.Point(0,0)])
    cv.drawRRect(rr,paint); cv.restore()
PALS=['pink','yellow','white','blue','tomato']
def hh(i,j,k=0): return (i*73856093^j*19349663^k*83492791^ (i*j*7+13))%997
def s2(cv,b):
    cv.clear(skia.Color(*rgb('pink')))
    g=eo(seg(b,5,5.5)); cv.drawCircle(960,540,230+1100*g,P('green'))
    cv.save(); cv.translate(960,540); z=mix(1.9,1,eio(seg(b,5.15,6.5)))*(1+.02*(b-6.5 if b>6.5 else 0)); cv.scale(z,z); cv.rotate(-14*(1-eio(seg(b,5.15,6.6))) if b>5.15 else -14*seg(b,5,5.15)*0-14*0 if b<=5.15 else 0)
    ts=(b-5)*SPB; sq=.30*math.exp(-ts*9)*math.cos(ts*26)
    for J in range(-7,7):
        for I in range(-11,11):
            cx,cy=(I+.5)*T,(J+.5)*T; d=math.hypot(cx,cy)/T
            bi,bj=(I+1)//2,(J+1)//2; blk=(I in(-1,0) and J in(-1,0))
            bd=math.hypot(bi*2,bj*2)
            s=1.0
            if not blk:
                s=spring((b-5.2-.085*bd)*SPB,15,8)
                if s<=0: continue
            loc=((I+1)&1,(J+1)&1); base={(0,0):0,(1,0):1,(1,1):2,(0,1):3}[loc]
            rA=base; rB=rA+1; tgt=(I+J)%4; rC=rB+((tgt-rB)%4 or 4); tg2=((I%4)//2*2+(J&1)*1+ (I&1)*3)%4; rD=rC+((tg2-rC)%4 or 4)
            r=rA; dl=.05*d
            e=lambda b0:spring((b-b0-dl)*SPB,14,9)
            r=mix(rA,rB,e(6)) if b<7+dl else mix(rB,rC,e(7)) if b<7.75+dl else mix(rC,rD,e(7.75))
            ci=hh(bi,bj)%5
            if blk: ci=4
            c=rgb(PALS[ci])
            for n,b0 in((1,6.9),(2,7.65)):
                k=seg(b,b0+dl,b0+dl+.2)
                if k>0 and not blk: c=tuple(mix(x,y,k) for x,y in zip(c,rgb(PALS[(hh(I,J,n)if n==1 else I+J+1)%5])))
            f=eio(seg(b,8.25+.045*d,8.55+.045*d))
            if f>0: c=tuple(mix(x,y,f) for x,y in zip(c,rgb('yellow')))
            cv.save()
            if blk and b<5.6: cv.scale(1+sq,1-sq)
            quarter(cv,cx,cy,s*(1+.012*(f>0)),T*(1-f),90*r,P(c)); cv.restore()
    cv.restore()


def draw(c, b, S): s2(c, b + 5)
