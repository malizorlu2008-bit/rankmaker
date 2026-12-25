import os,io,sys,math,json
sys.path.insert(0,'work')
from fontTools.ttLib import TTFont as FT
from fontTools.varLib.instancer import instantiateVariableFont as inst
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor as X
from PIL import Image
MM=72/25.4;W,H=480*MM,240*MM;OUT=sys.argv[1] if len(sys.argv)>1 else 'fin/Kubadabad.pdf'
for src,dst,wg in(('Brygada1918','B',400),('Brygada1918','BB',600),('Brygada1918-Italic','BI',400),('SofiaSansCondensed','S',430),('SofiaSansCondensed','SB',700)):
    p=f'fonts/x{dst}.ttf'
    if not os.path.exists(p):
        f=FT(f'fonts/{src}.ttf');d={a.axisTag:a.defaultValue for a in f['fvar'].axes};d['wght']=max(f['fvar'].axes[0].minValue,wg) if len(f['fvar'].axes)==1 else wg;g=inst(f,d)
        for r in g['name'].names:
            if r.nameID in(1,3,4,6,16):r.string='KB'+dst
        g.save(p)
    pdfmetrics.registerFont(TTFont(dst,p))
INK,GLZ,KOB,TUR,PAT,GRI,SOL=map(X,('#17151C','#F1F2EE','#1A2A6C','#117C8A','#4E2F4B','#5E6068','#C9CCC8'));BEY=X('#FFFFFF')
c=canvas.Canvas(OUT,pagesize=(W,H),pageCompression=1);c.setTitle('Kubadabad Sarayı');c.setAuthor('');c.setSubject('Kubadabad Sarayı: belgelere dayanan üç boyutlu model, plan ve kesitler')
sw=pdfmetrics.stringWidth
def t(x,y,s,f='B',z=14,col=INK,al='l',cs=0):
    o=c.beginText();w=sw(s,f,z)+cs*max(0,len(s)-1);o.setTextOrigin(x-(w if al=='r' else w/2 if al=='c' else 0),H-y);o.setFont(f,z);o.setFillColor(col);o.setCharSpace(cs);o.textOut(s);c.drawText(o);return w
def wrap(s,f,z,w):
    l='';o=[]
    for q in s.split(' '):
        n=(l+' '+q).strip()
        if l and sw(n,f,z)>w:o.append(l);l=q
        else:l=n
    return o+[l]
def p(x,y,s,w,f='B',z=14,ld=20,col=INK,ara=9):
    if f=='B' and z<=15:z,ld=max(16.6,z*1.17),max(21.6,ld*1.12)
    for k,par in enumerate(s.split('\n')):
        if k:y+=ara
        for l in wrap(par,f,z,w):t(x,y,l,f,z,col);y+=ld
    return y
def bas(x,y,s,w,z=40,col=INK):
    for l in wrap(s,'B',z,w):t(x,y,l,'B',z,col,cs=-z*.012);y+=z*1.04
    return y
def not_(x,y,s,w,col=GRI,z=13,ld=16):return p(x,y,s,w,'S',z,ld,col,4)
def rect(x,y,w,h,col):
    if y+h>H-1:h+=1
    if x+w>W-1:w+=1
    c.setFillColor(col);c.rect(x,H-y-h,w,h,0,1)
EKS=[]
def yol(v):
    for q in(f'r/{v}_F.png',f'r/{v}_t.png',v):
        if os.path.exists(q):
            if '_t.png' in q:EKS.append(v)
            return q
    EKS.append(v);return None
def im(v,x,y,w,h,fx=.5,fy=.5,q=90,dpi=170,zoom=1):
    P=yol(v);a=Image.open(P).convert('RGB') if P else Image.new('RGB',(800,400),(120,130,140));r=w/h;w0,h0=a.size
    cw,ch=(h0*r,h0) if w0/h0>r else (w0,w0/r);cw/=zoom;ch/=zoom;ox,oy=(w0-cw)*fx,(h0-ch)*fy;a=a.crop((int(ox),int(oy),int(ox+cw),int(oy+ch)))
    m=int(w/72*dpi)
    if a.width>m:a=a.resize((m,int(m/r)),Image.LANCZOS)
    b=io.BytesIO();a.save(b,'JPEG',quality=q,subsampling=0);b.seek(0);c.drawImage(ImageReader(b),x,H-y-h-(.8 if y+h>H-1 else 0),w+(.8 if x+w>W-1 else 0),h+(.8 if y+h>H-1 else 0))
def png(v,x,y,w,h):
    if os.path.exists(v):c.drawImage(ImageReader(Image.open(v).convert('RGBA')),x,H-y-h,w,h,mask='auto')
def yolu(polys,f):# cift-tek dolgulu cokgenler
    q=c.beginPath()
    for po in polys:
        for h in po:
            a=[f(*k) for k in h];q.moveTo(*a[0]);[q.lineTo(*k) for k in a[1:]];q.close()
    return q
def dolu(polys,f,col,st=None,lw=.4):
    if not polys:return
    c.setFillColor(col);c._fillMode=0
    if st:c.setStrokeColor(st);c.setLineWidth(lw)
    c.drawPath(yolu(polys,f),1 if st else 0,1,fillMode=0)
def cz(a,b,col=INK,lw=.5,ds=None):
    c.setStrokeColor(col);c.setLineWidth(lw);c.setDash(ds or []);c.line(a[0],H-a[1],b[0],H-b[1]);c.setDash([])
def olcek(x,y,pm,boy,ad,col=INK,n=5):
    s=boy/n
    for i in range(n):
        c.setFillColor(col if i%2==0 else BEY);c.setStrokeColor(col);c.setLineWidth(.5);c.rect(x+i*s*pm,H-y,s*pm,3.2,1,1)
    t(x,y+15,'0','S',12,col);t(x+boy*pm,y+15,f'{boy:g} m','S',12,col,'r');t(x,y-8,ad,'S',13,col)
def et(x,y,s,col=INK,al='c',z=10.5,f='S'):
    z=max(z*1.2,12.6)# iki satirli etiket
    for i,l in enumerate(s.split('|')):t(x,y+i*13.2,l,f,z,col,al)
def son():c.showPage()
J=json.load(open('work/cizim.json'))
exec(open('work/sayfalar.py').read())
c.save();print(OUT,round(os.path.getsize(OUT)/1e6,1),'MB','eksik/taslak:',EKS)
