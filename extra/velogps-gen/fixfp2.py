import sys, glob, os, math
sys.path.insert(0,'/tmp/vgps/gen')
from sexp import *
LIB='/home/skndr/WS/TunisianEmbedded/projects/gps/boards/velogps/lib/velogps_parts.pretty'
REN={
 'FPC-SMD_P0.5-10P_FGS-XJ-H2.0':{'11':'MP','12':'MP'},
 'FPC-SMD_6P-P0.50_HC-FPC-05-09-6RLTAG':{'7':'MP','8':'MP'},
 'CONN-SMD_2P-P1.25_XUNPU_WAFER-MX1.25-2PWB':{'3':'MP','4':'MP'},
 'SW-SMD_2P-TS24CA':{'3':'','4':''},
 'BUZ-SMD_4P-L8.5-W8.5-P8.50-BR':{'4':'2','2':'','3':''},
 'SW-SMD_4P-L5.1-W5.1-P3.70-LS6.5-TL_H1.5':{'1':'1','2':'1','3':'2','4':'2'},
 'TF-SMD_TF-018':{'10':'SH'},
}
for path in sorted(glob.glob(LIB+'/*.kicad_mod')):
    name=os.path.basename(path)[:-10]
    t=parse(open(path).read())[0]
    xs=[];ys=[]
    keep=[]
    for e in t:
        if isinstance(e,list) and e and e[0] in ('fp_line','fp_circle','fp_arc','fp_rect','fp_poly'):
            ly=find(e,'layer')
            if ly and ly[1] in ('F.CrtYd','B.CrtYd'): continue
            if ly and ly[1] in ('F.SilkS','F.Fab'):
                for k in ('start','end','center','mid'):
                    v=find(e,k)
                    if v: xs.append(float(v[1])); ys.append(float(v[2]))
                pts=find(e,'pts')
                if pts:
                    for xy in findall(pts,'xy'): xs.append(float(xy[1])); ys.append(float(xy[2]))
        if isinstance(e,list) and e and e[0]=='pad':
            n=str(e[1])
            if name in REN and n in REN[name]: e[1]=REN[name][n]
            at=find(e,'at'); sz=find(e,'size')
            x,y=float(at[1]),float(at[2]); a=float(at[3]) if len(at)>3 else 0
            w,h=float(sz[1]),float(sz[2])
            if round(a)%180==90: w,h=h,w
            xs+= [x-w/2,x+w/2]; ys+=[y-h/2,y+h/2]
        if isinstance(e,list) and e and e[0]=='model':
            e[1]='${KIPRJMOD}/lib/velogps_parts.3dshapes/'+os.path.basename(e[1]).replace('.wrl','.step')
        keep.append(e)
    m=0.25
    x0,x1,y0,y1=min(xs)-m,max(xs)+m,min(ys)-m,max(ys)+m
    r=lambda v: round(v*20)/20
    x0,y0=math.floor(x0*20)/20,math.floor(y0*20)/20; x1,y1=math.ceil(x1*20)/20,math.ceil(y1*20)/20
    keep.insert(len(keep)-0, [Sym('fp_rect'),[Sym('start'),x0,y0],[Sym('end'),x1,y1],[Sym('layer'),'F.CrtYd'],[Sym('width'),0.05]])
    keep[1]=Sym('velogps_parts:'+name) if False else name
    open(path,'w').write(dump(keep)+'\n')
    print(name, sorted({str(p[1]) for p in findall(keep,'pad')}), '%.2f x %.2f'%(x1-x0,y1-y0))
