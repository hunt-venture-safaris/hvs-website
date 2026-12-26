import math, sys

from horn_icons import bez, ribbon, helix
def P(pts): return "M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in pts)+"Z"
def smooth(pts, closed=True):
    # Catmull-Rom to cubic bezier path
    n=len(pts); d=f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(n if closed else n-1):
        p0=pts[(i-1)%n]; p1=pts[i]; p2=pts[(i+1)%n]; p3=pts[(i+2)%n]
        c1=(p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6); c2=(p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d+=f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d+"Z"
# body outline (facing right), smooth parts; legs as separate tapered polygons
def body(stock=1.0, belly=86):
    b=[(52,52),(70,46),(95,44),(118,41),(128,40),(136,34),(144,24),(150,20),(156,22),(165,30),(168,34),(165,38),(156,40),(148,44),(142,54),(138,66),(132,78),(120,84),(100,belly),(78,belly),(62,84),(50,78),(46,66),(46,58)]
    return smooth(b)
def leg(x_top, y_top, x_hoof, w_top=9, w_hoof=4, y_hoof=128, knee=None):
    kx = knee if knee is not None else (x_top+x_hoof)/2
    pts=[(x_top-w_top/2,y_top),(x_top+w_top/2,y_top),(kx+w_hoof/2+1,y_top+(y_hoof-y_top)*0.55),(x_hoof+w_hoof/2,y_hoof),(x_hoof-w_hoof/2-1,y_hoof),(kx-w_hoof/2-1,y_top+(y_hoof-y_top)*0.55)]
    return P(pts)
LEGS=[leg(126,72,129),leg(116,76,119,8,3.5,126),leg(64,74,62,11,4,128,66),leg(54,70,50,10,3.5,126,55)]
TAIL=smooth([(48,54),(40,50),(38,56),(46,60)])
EAR="M141 27 L131 25 L139 31Z"
def beard(kind):
    if kind=="markhor_big":   # long shaggy beard and mane down the neck and chest
        return smooth([(160,38),(156,48),(150,62),(144,80),(138,96),(132,86),(128,96),(126,80),(132,64),(140,48),(148,40)])
    if kind=="markhor":
        return smooth([(160,38),(155,50),(148,66),(140,84),(134,78),(130,86),(132,66),(140,50),(148,40)])
    if kind=="ibex":
        return smooth([(162,37),(160,46),(156,52),(153,44),(154,38)])
    if kind=="urial":  # throat ruff (bib)
        return smooth([(150,42),(146,56),(142,72),(138,86),(133,78),(130,88),(130,70),(138,52),(144,42)])
    if kind=="urial_small":
        return smooth([(150,42),(146,56),(141,70),(136,64),(134,72),(136,56),(142,44)])
    return ""
def horns(kind):
    if kind=="astore":
        return helix(bez((148,22),(140,0),(124,-22),(108,-44),140),7,1.6,2.3,flare=2.4)
    if kind=="kashmir":
        return helix(bez((148,22),(142,2),(134,-20),(128,-42),140),7,1.6,3.0,flare=1.7)
    if kind=="sulaiman":
        return helix(bez((149,22),(147,4),(144,-18),(142,-40),140),6.5,1.5,4.2,flare=1.2)
    if kind=="hibex":
        return ribbon(bez((147,22),(140,-14),(110,-22),(96,6)),9,2)
    if kind=="sindh":
        return ribbon(bez((147,22),(142,-20),(106,-26),(104,12)),7.5,1.6)
    if kind=="bluesheep":
        return ribbon(bez((146,22),(132,8),(118,16),(122,34)),8,2)
    if kind=="blandford":
        return ribbon(bez((146,21),(124,2),(108,30),(132,44)),9,2)
    if kind=="punjab":
        return ribbon(bez((146,21),(130,8),(118,28),(134,38)),7.5,1.8)
SPEC={"astore":("astore","markhor_big"),"kashmir":("kashmir","markhor_big"),"sulaiman":("sulaiman","markhor"),
      "hibex":("hibex","ibex"),"bluesheep":("bluesheep",""),"blandford":("blandford","urial"),"sindh":("sindh","ibex"),"punjab":("punjab","urial_small")}
def animal(k):
    h,bd=SPEC[k]
    parts=[body(),TAIL,EAR,horns(h)]+LEGS+([beard(bd)] if bd else [])
    return "".join(f'<path d="{p}"/>' for p in parts)
VIEW="30 -52 145 182"

def hind(dx=0, dy=0):
    pts=[(72,66),(74,80),(68,94),(63,104),(63,118),(64,128),(57,128),(57,116),(56,106),(52,98),(46,84),(46,70)]
    return smooth([(x+dx,y+dy) for x,y in pts])
def fore(dx=0, dy=0):
    pts=[(118,70),(134,70),(136,80),(131,94),(131,110),(132,128),(125,128),(125,112),(124,98),(120,86)]
    return smooth([(x+dx,y+dy) for x,y in pts])
BODY2=smooth([(52,50),(70,45),(96,44),(116,40),(128,38),(136,32),(143,23),(150,19),(157,21),(166,30),(168,35),(164,38),(156,39),(149,43),(143,54),(138,68),(132,78),(118,84),(98,86),(78,85),(62,82),(48,74),(45,62)])
def horns2(kind, far=False):
    o = -5 if far else 0   # far horn sits a little behind (to the left) and is drawn darker
    if kind=="astore":
        return helix(bez((148+o*0.4,22),(140+o,0),(124+o*2.2,-22),(108+o*4,-44),140),7,1.6,2.3,flare=2.4)
    if kind=="kashmir":
        return helix(bez((148+o*0.4,22),(142+o,2),(134+o*2,-20),(128+o*3.2,-42),140),7,1.6,3.0,flare=1.7)
    if kind=="sulaiman":
        return helix(bez((149+o*0.4,22),(147+o*0.6,4),(144+o*1.2,-18),(142+o*1.8,-40),140),6.5,1.5,4.2,flare=1.2)
    if kind=="hibex":
        return ribbon(bez((147+o*0.4,22),(140+o,-14),(110+o,-22),(96+o,6)),9,2)
    if kind=="sindh":
        return ribbon(bez((147+o*0.4,22),(142+o,-20),(106+o,-26),(104+o,12)),7.5,1.6)
    if kind=="bluesheep":
        return ribbon(bez((146+o*0.4,22),(132+o,8),(118+o,16),(122+o,34)),8,2)
    if kind=="blandford":
        return ribbon(bez((146+o*0.4,21),(124+o,2),(108+o,30),(132+o,44)),9,2)
    if kind=="punjab":
        return ribbon(bez((146+o*0.4,21),(130+o,8),(118+o,28),(134+o,38)),7.5,1.8)
def beard2(kind):
    if kind=="markhor_big":
        return smooth([(161,37),(158,48),(152,62),(146,80),(140,100),(136,112),(131,100),(127,108),(126,90),(130,72),(138,52),(148,40)])
    if kind=="markhor":
        return smooth([(161,37),(157,50),(150,66),(142,86),(137,96),(132,88),(129,94),(131,72),(140,50),(148,40)])
    if kind=="ibex":
        return smooth([(163,36),(162,46),(158,54),(154,46),(155,38)])
    if kind=="urial":
        return smooth([(151,42),(147,58),(142,76),(138,96),(133,88),(129,98),(129,76),(136,54),(144,42)])
    if kind=="urial_small":
        return smooth([(151,42),(146,58),(140,74),(135,68),(132,76),(135,56),(142,44)])
    return ""
def animal2(k, near="#d4ab62", far="#8f7140"):
    h,bd=SPEC[k]
    back = f'<g fill="{far}"><path d="{horns2(h,True)}"/><path d="{hind(11,-3)}"/><path d="{fore(-10,-3)}"/></g>'
    front = [BODY2,TAIL,EAR,hind(),fore(),horns2(h)]+([beard2(bd)] if bd else [])
    return back+f'<g fill="{near}">'+"".join(f'<path d="{p}"/>' for p in front)+'</g>'
