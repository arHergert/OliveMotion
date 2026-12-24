"""Skill-Tags ueber dem ganzen Film. b ist der Beat ab Filmanfang."""
from motion import *
from common import *
TAGS=[('Timing',1),('Pattern',5.3),('Typography',9),('3D',13.4),('Character',17),('Particles',21.3),('Match cuts',25)]
PF=font(INT,36); EX=160
PG=(1600-sum(PF.measureText(s)+70 for s,_ in TAGS)+14)/6
def draw(cv,b):
    e=eio(seg(b,27.95,28.8))
    x=mix(60,EX,e)
    for i,(s,b0) in enumerate(TAGS):
        w=PF.measureText(s)+56
        if b>=b0:
            k=spring((b-b0)*SPB,16,9); y=mix(1012,900,e); jump=0
            if b>=28: jump=-34*math.sin(math.pi*seg(b,28.1+i*.09,28.6+i*.09))
            if b>30: jump+=-16*math.sin(math.pi*seg(b,30+i*.1,30.4+i*.1))
            cv.save(); cv.translate(x+w/2,y+jump); cv.scale(k,k)
            cv.drawRoundRect(skia.Rect.MakeLTRB(-w/2,-33,w/2,33),33,33,P('white')); cv.drawString(s,-w/2+28,13,PF,P('ink')); cv.restore()
        x+=w+14+e*PG
