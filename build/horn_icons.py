import math
def cork(x0,y0,x1,y1,amp0,amp1,turns,n=120):
    # corkscrew drawn as a sinusoid around the axis whose amplitude grows; returns two edge polylines -> filled ribbon
    pts=[]
    dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L; px,py=-uy,ux
    for i in range(n+1):
        t=i/n; a=amp0+(amp1-amp0)*t
        s=math.sin(t*turns*2*math.pi)
        pts.append((x0+dx*t+px*a*s, y0+dy*t+py*a*s, t))
    return pts
def ribbon(pts,w0,w1):
    # build a tapered filled shape along polyline
    L=[];R=[]
    for i,(x,y,t) in enumerate(pts):
        j=min(i+1,len(pts)-1); k=max(i-1,0)
        tx,ty=pts[j][0]-pts[k][0],pts[j][1]-pts[k][1]; m=math.hypot(tx,ty) or 1
        nx,ny=-ty/m,tx/m; w=(w0+(w1-w0)*t)/2
        L.append((x+nx*w,y+ny*w)); R.append((x-nx*w,y-ny*w))
    poly=L+R[::-1]
    return "M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in poly)+"Z"
def bez(p0,p1,p2,p3,n=80):
    out=[]
    for i in range(n+1):
        t=i/n; mt=1-t
        x=mt**3*p0[0]+3*mt*mt*t*p1[0]+3*mt*t*t*p2[0]+t**3*p3[0]
        y=mt**3*p0[1]+3*mt*mt*t*p1[1]+3*mt*t*t*p2[1]+t**3*p3[1]
        out.append((x,y,t))
    return out
def mirror(path):
    import re
    return re.sub(r"(-?\d+\.?\d*) (-?\d+\.?\d*)",lambda m:f"{100-float(m.group(1)):.1f} {m.group(2)}",path)
HEAD="M43 44 Q50 39 57 44 Q58 58 55 72 Q52 80 50 80 Q48 80 45 72 Q42 58 43 44Z"
EARS="M43 47 Q34 46 31 50 Q36 52 43 51Z"
def icon(kind):
    if kind=="astore":   # flare-horned: wide open corkscrew flaring out
        h=ribbon(cork(45,43,12,4,1,6,2.2),7,1.5)
    elif kind=="kashmir":
        h=ribbon(cork(45,43,24,2,1,4,2.8),7,1.5)
    elif kind=="sulaiman":  # straight, tight corkscrew
        h=ribbon(cork(46,43,38,0,1,3.2,3.5),7,1.5)
    elif kind=="hibex":  # long scimitar, sweeping up and back
        h=ribbon(bez((46,43),(40,25),(26,10),(16,14)),7.5,1.5)
    elif kind=="sindh":  # scimitar, more strongly curved, knobby
        h=ribbon(bez((46,43),(38,18),(22,6),(14,22)),7.5,1.5)
    elif kind=="bluesheep":  # out sideways then curving back up
        h=ribbon(bez((45,44),(30,34),(12,40),(12,26)),7,1.5)
    elif kind=="blandford":  # urial curl: out, down and forward
        h=ribbon(bez((45,43),(24,30),(8,50),(24,62)),7,1.5)
    elif kind=="punjab":
        h=ribbon(bez((45,43),(28,32),(14,46),(26,56)),7,1.8)
    return f'<path d="{h}"/><path d="{mirror(h)}"/><path d="{EARS}"/><path d="{mirror(EARS)}"/><path d="{HEAD}"/>'
KINDS=[("astore","Astore markhor"),("kashmir","Kashmir markhor"),("sulaiman","Sulaiman markhor"),("hibex","Himalayan ibex"),("bluesheep","Blue sheep"),("blandford","Blandford urial"),("sindh","Sindh ibex"),("punjab","Punjab urial")]

def helix(axis, w0, w1, turns, flare=1.0):
    """Twisted horn: along an axis curve, the flange swings side to side, like a corkscrew seen from the front."""
    L=[];R=[]
    n=len(axis)
    for i,(x,y,t) in enumerate(axis):
        j=min(i+1,n-1); k=max(i-1,0)
        tx,ty=axis[j][0]-axis[k][0],axis[j][1]-axis[k][1]; m=math.hypot(tx,ty) or 1
        nx,ny=-ty/m,tx/m
        w=w0+(w1-w0)*t
        s=math.sin(t*turns*2*math.pi)
        fl=w*flare*(0.35+0.65*t if flare>1 else 1)
        a=w*0.5+fl*0.55*max(s,0); b=w*0.5+fl*0.55*max(-s,0)
        L.append((x+nx*a,y+ny*a)); R.append((x-nx*b,y-ny*b))
    poly=L+R[::-1]
    return "M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in poly)+"Z"
def icon2(kind):
    if kind=="astore":
        h=helix(bez((46,43),(34,30),(18,18),(10,2),140),6,1.2,2.2,flare=2.2)
    elif kind=="kashmir":
        h=helix(bez((46,43),(38,30),(30,16),(26,0),140),6,1.2,3.0,flare=1.6)
    elif kind=="sulaiman":
        h=helix(bez((47,43),(44,30),(41,14),(39,-2),140),5.5,1.2,4.2,flare=1.2)
    elif kind=="hibex":
        h=ribbon(bez((46,43),(40,24),(27,8),(15,12)),7.5,1.4)
    elif kind=="sindh":
        h=ribbon(bez((46,43),(36,14),(18,4),(16,26)),6.5,1.2)
    elif kind=="bluesheep":
        h=ribbon(bez((45,44),(30,34),(12,40),(12,26)),7,1.5)
    elif kind=="blandford":
        h=ribbon(bez((45,43),(22,26),(4,48),(22,64)),7.5,1.6)
    elif kind=="punjab":
        h=ribbon(bez((45,43),(28,32),(14,46),(26,56)),6.5,1.8)
    return f'<path d="{h}"/><path d="{mirror(h)}"/><path d="{EARS}"/><path d="{mirror(EARS)}"/><path d="{HEAD}"/>'
