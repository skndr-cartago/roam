import sys, copy
sys.path.insert(0,'.')
from sexp import *
src='/tmp/vgps/usbimp/velogps_parts.pretty/USB-C-SMD_JS16T-TYPE-C477-DWH4-FSQ.kicad_mod'
t=parse(open(src).read())[0]
out=[]
xs=[];ys=[]
dup={'A1B12':('A1','B12'),'A4B9':('A4','B9'),'B1A12':('B1','A12'),'B4A9':('B4','A9')}
for e in t:
    if isinstance(e,list) and e and e[0]=='pad':
        n=str(e[1]); at=find(e,'at'); sz=find(e,'size')
        x,y=float(at[1]),float(at[2]); w,h=float(sz[1]),float(sz[2])
        xs+=[x-w/2,x+w/2]; ys+=[y-h/2,y+h/2]
        if n in dup:
            a,b=dup[n]; e[1]=a; e2=copy.deepcopy(e); e2[1]=b; out.append(e); out.append(e2); continue
        if n in ('1','2','3','4'): e[1]='SH'
        if n=='': e[2]=Sym('np_thru_hole'); e[3]=Sym('circle')
    if isinstance(e,list) and e and e[0] in ('fp_line','fp_circle','fp_arc') :
        ly=find(e,'layer')
        if ly and ly[1] in ('F.CrtYd',): continue
        if ly and ly[1] in ('F.SilkS','F.Fab'):
            for k in ('start','end'):
                v=find(e,k)
                if v: xs.append(float(v[1])); ys.append(float(v[2]))
    if isinstance(e,list) and e and e[0]=='model':
        e[1]='${KIPRJMOD}/lib/velogps_parts.3dshapes/USB-C-SMD_JS16T-TYPE-C477-DWH4-FSQ.step'
    out.append(e)
x0,x1,y0,y1=min(xs)-0.25,max(xs)+0.25,min(ys)-0.25,max(ys)+0.25
out.append([Sym('fp_rect'),[Sym('start'),round(x0,2),round(y0,2)],[Sym('end'),round(x1,2),round(y1,2)],[Sym('layer'),'F.CrtYd'],[Sym('width'),0.05]])
print('crtyd',x0,y0,x1,y1)
open('/tmp/vgps/usb_fixed.kicad_mod','w').write(dump(out)+'\n')
