import os,io,sys,math
from fontTools.ttLib import TTFont as FT
from fontTools.varLib.instancer import instantiateVariableFont as inst
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor as X
from PIL import Image
W,H=1136,560;OUT=sys.argv[1] if len(sys.argv)>1 else 'fin/Kubadabad_3B_Atlas.pdf'
for src,dst,ax in(('Lora.ttf','L.ttf',{'wght':400}),('LoraI.ttf','LI.ttf',{'wght':400}),('Plex.ttf','P.ttf',{'wght':400}),('Plex.ttf','PB.ttf',{'wght':700})):
    if not os.path.exists('fonts/'+dst):
        f=FT('fonts/'+src);d={a.axisTag:a.defaultValue for a in f['fvar'].axes};d.update(ax);g=inst(f,d)
        for r in g['name'].names:
            if r.nameID in(1,3,4,6,16):r.string='KA'+dst[:-4]
        g.save('fonts/'+dst)
    pdfmetrics.registerFont(TTFont(dst[:-4],'fonts/'+dst))
DARK,CREAM,ACC,GOLD,TXT,GREY,RUST,LT,RULE,DRULE=map(X,('#0A3035','#FAF6EC','#067570','#EAC179','#103638','#45605D','#99552C','#C7DDDB','#D5D9CE','#365F62'))
c=canvas.Canvas(OUT,pagesize=(W,H),pageCompression=1);c.setTitle('Kubadabad: Üç Boyutlu Atlas');c.setAuthor('');c.setSubject('Kubadabad Sarayı üç boyutlu model ve belge atlası')
sw=pdfmetrics.stringWidth
def t(x,y,s,f='P',z=14.1,col=TXT,cs=0,right=False):
    o=c.beginText();w=sw(s,f,z)+cs*(len(s)-1)
    o.setTextOrigin(x-w if right else x,H-y);o.setFont(f,z);o.setFillColor(col);o.setCharSpace(cs);o.textOut(s);c.drawText(o);return w
def wrap(s,f,z,w):
    out=[]
    for par in s.split('\n'):
        l=''
        for q in par.split(' '):
            n=(l+' '+q).strip()
            if l and sw(n,f,z)>w:out.append(l);l=q
            else:l=n
        out.append(l)
    return out
def p(x,y,s,w,f='P',z=14.1,ld=18.6,col=TXT):
    for l in wrap(s,f,z,w):t(x,y,l,f,z,col);y+=ld
    return y
def rule(x0,x1,y,col=RULE,w=.8):c.setStrokeColor(col);c.setLineWidth(w);c.line(x0,H-y,x1,H-y)
CACHE={}
def im(path,x,y,w,h,mode='cover',q=91,mx=2.35,bg=None,focus=(.5,.5)):
    k=(path,w,h,mode)
    a=Image.open(path).convert('RGB') if os.path.exists(path) else Image.new('RGB',(900,600),(150,160,160))
    if mode=='cover':
        r=w/h;W0,H0=a.size
        if W0/H0>r:n=int(H0*r);o=int((W0-n)*focus[0]);a=a.crop((o,0,o+n,H0))
        else:n=int(W0/r);o=int((H0-n)*focus[1]);a=a.crop((0,o,W0,o+n))
    else:
        if bg:c.setFillColor(bg);c.rect(x,H-y-h,w,h,0,1)
        s=min(w/a.width,h/a.height);nw,nh=a.width*s,a.height*s;x+=(w-nw)/2;y+=(h-nh)/2;w,h=nw,nh
    if a.width>w*mx:a=a.resize((int(w*mx),int(h*mx)),Image.LANCZOS)
    b=io.BytesIO();a.save(b,'JPEG',quality=q,subsampling=0);b.seek(0);c.drawImage(ImageReader(b),x,H-y-h,w,h);return x,y,w,h
def star(x,y,s,col):
    c.setStrokeColor(col);c.setLineWidth(s*.035);cx,cy=x+s/2,H-y-s/2
    for R in(.49,.36):
        for o in(0,45):
            q=c.beginPath()
            for k in range(4):a=math.radians(o+90*k);(q.moveTo if k==0 else q.lineTo)(cx+R*s*math.cos(a),cy+R*s*math.sin(a))
            q.close();c.drawPath(q)
    c.circle(cx,cy,s*.10,1,0)
def dot(cx,cy,s,r=10,z=9,to=None):
    c.setFillColor(ACC);c.setStrokeColor(X('#FFFFFF'));c.setLineWidth(1.3);c.circle(cx,H-cy,r,1,1);t(cx-sw(s,'PB',z)/2,cy+z*.35,s,'PB',z,X('#FFFFFF'))
    if to:c.linkRect('',to,(cx-r-2,H-cy-r-2,cx+r+2,H-cy+r+2),relative=0,thickness=0)
def bg(col):c.setFillColor(col);c.rect(0,0,W,H,0,1)
no=0
def new(key,title):
    global no
    if no:c.showPage()
    no+=1;c.bookmarkPage(key);c.addOutlineEntry(title,key,0)
def side(key,label,title,body,foot,img,photo=None,cap=None,note=None,focus=(.5,.5)):
    new(key,' '.join(title));bg(CREAM);im(img,296,0,840,560,focus=focus);t(26,36,label,'PB',10.8,ACC,1.0);rule(26,270,50);y=89
    for l in title:t(26,y,l,'L',30 if max(sw(q,'L',30) for q in title)<=246 else 26,TXT);y+=34
    y+=6
    for b in body:y=p(26,y,b,244,z=13.6,ld=18.0)+7
    if photo:
        h=min(158,(442 if note else 470)-(20 if not note else 30)-y+4);n=im(photo,26,y-6,244,h,'fit');y=y-6+h+13
        for l in wrap(cap,'P',10.3,244):t(26,y,l,'P',10.3,GREY);y+=13
    if note:
        L=wrap(note,'LI',12.1,244);y0=max(y+6,507-12-16*len(L));c.setStrokeColor(RUST);c.setLineWidth(1.2);c.line(26,H-y0,62,H-y0);p(26,y0+16,note,244,'LI',12.1,16,RUST);end=y0+16*len(L)+4
        if end>505:print('TASMA',key,end)
    rule(26,270,512);t(26,532,foot,'PB',10.3,ACC,.5);t(270,532,f'{no:02d}','PB',11.2,TXT,right=True);link(26,532,sw(foot,'PB',10.3)+20,'kaynak')
def link(x,y,w,to):c.linkRect('',to,(x-3,H-y-5,x+w+3,H-y+12),relative=0,thickness=0)
def wide(key,label,title,dark=False):
    new(key,title);bg(DARK if dark else CREAM);A=GOLD if dark else ACC;star(26,19,22,A);t(57,34,label,'PB',10.8,A,1.0);t(1108,34,f'KUBADABAD   /   {no:02d}','PB',10.8,A,1.0,right=True);t(26,85,title,'L',32,CREAM if dark else TXT);rule(27,1108,104,DRULE if dark else RULE)
def foot(src,lab='KAYNAKLAR  ›',to='kaynak',dark=False):
    rule(27,1108,512,DRULE if dark else RULE);t(27,533,src,'P',11.2,LT if dark else GREY);w=t(1108,533,lab,'PB',10.3,GOLD if dark else ACC,.6,right=True);link(1108-w,533,w,to)
R=lambda n:f'r/{n}_F.png';S=lambda n:'src/'+n
WH=X('#FFFFFF')
# 1 kapak
new('kapak','Kapak');bg(DARK);im(R('hava'),296,0,840,560);star(26,32,36,GOLD);t(26,105,'BEYŞEHİR / YENİŞAR','PB',10.8,GOLD,1.0);t(26,170,'Kubadabad','L',43.3,CREAM);t(26,210,'Üç boyutlu atlas','LI',27.4,GOLD);rule(26,62,243,GOLD,1.4)
p(26,280,'I. Alâeddin Keykubad’ın göl kıyısındaki sarayı, kazı planlarından ölçülü bir modele dönüştü. Bu atlastaki bütün sahneler o tek modelin içinden çekildi.',244,z=15,ld=21.5,col=LT)
t(26,424,'XIII. yüzyılın ilk yarısı','PB',12.2,GOLD);p(26,444,'Kazı planları, arşiv fotoğrafları ve gezilebilir saray modeli',244,z=13,ld=18,col=LT);rule(26,270,512,DRULE);t(26,532,'01 / HAVADAN, İKİNDİ','PB',10.3,GOLD,.5);t(270,532,'01','PB',11.2,GOLD,right=True)
# 2 yer
wide('yer','YER VE BELGE','Beyşehir Gölü’nün batı kıyısında')
im(S('im-001.jpg'),27,120,340,300,'fit',bg=WH);im(S('im-002.jpg'),384,120,724,300,'cover',focus=(.5,.5))
t(27,442,'Gölyaka paftası','PB',14,ACC);p(27,461,'Kırmızı noktalı çizgi birinci derece arkeolojik sit sınırıdır. Yerin eski adı Hoyran’dır.',340,z=12.8,ld=17)
t(384,442,'Bugün yerinde olan','PB',14,ACC);p(384,461,'Duvarların alt sıraları ayakta. Suya inen iki paralel açıklık kayıkhaneye, sağındaki yakın duvarlar Küçük Saray’a, gerideki geniş taban ise Büyük Saray’a aittir. Model bu izlerin üzerine kuruldu.',724,z=12.8,ld=17)
foot('Harita ve hava fotoğrafı: Konya Büyükşehir Belediyesi, 2016, sunum s. 113 [8]. Yer adı ve konum [9, 10].')
# 3 plan
wide('plan','KAZI PLANINDAN MODELE','Kıyı boyunca üç yapı')
a=im(S('im-003.jpg'),27,120,520,346,'fit',bg=WH);b=im(R('plan'),563,120,545,363.3)
f=lambda x,y:(b[0]+(.5-(x+55)/340)*b[2],b[1]+((y+73)/(340/1.5)+.5)*b[3])
import cmath
sys.path.insert(0,'work');from views import ks,kh
for s,(x,y),to in(('1',(37,-20),'kesit'),('2',ks(11,11,0)[:2],'ksaray'),('3',kh(12,12,0)[:2],'kayikhane')):dot(*f(x,y),s,to=to)
t(27,484,'Çeken’in vaziyet planı','PB',12.5,ACC);t(27,501,'Kuzey solda, göl üst taraftadır.','LI',12,RUST)
x=563
for s,q in(('1','Büyük Saray'),('2','Küçük Saray'),('3','Kayıkhane')):dot(x+8,497,s,8,8.5);x+=22+t(x+22,501,q,'PB',12.5,TXT)+20
t(1108,501,'Model, aynı yönde tepeden','LI',12,RUST,right=True)
foot('M. Çeken’in vaziyet planı, A. Yavuzyılmaz, s. 218, çizim 14 [10]. Yön ve yerleşim kontrolü [1, s. 96]. Üç ana yapı dışındaki binalar şematiktir.')
# 4 kesit
side('kesit','ÜÇ BOYUTLU MODEL',['Çatı kalkınca'],['Soldaki yedi hücrenin önünden taçkapıya yürüyün. Hol sizi kabul salonuna, oradan taht eyvanına çıkarır. Sağda göle bakan geniş teras uzanır.'],'PLAN / [1, 2, 3, 9]',R('kesit'),S('im-005.jpg'),'Büyük Saray planı. Y. Acıoğlu, çizim 1 [2].','Duvar izleri plandan alındı. Duvar yükseklikleri, üst örtü ve eşyalar öneridir.')
# 5 duraklar
new('duraklar','Beş durak');bg(CREAM);B=im(R('ust'),296,31,840,840/1.6857);t(26,36,'MODELİN İÇİNDE','PB',10.8,ACC,1.0);rule(26,270,50);t(26,89,'Beş durak','L',30,TXT)
g=lambda gx,gy:(B[0]+((gx-37.5)/84+.5)*B[2],B[1]+(.5-(-gy+22.7)/(84/1.6857))*B[3]);y=134
for s,n_,d,to,pt in(('01','Ön avlu','Yedi hücre ve çeşme','avlu',(14,14)),('02','Taht eyvanı','Taş zeminden tuğla sekiye','taht',(42.8,11.8)),('03','R odası','Tavus kuşlu alçı nişler','roda',(45.6,18.6)),('04','Sultanî hamam','Göbek taşı ve sıcak havuz','ksaray',(14.2,36)),('05','Seyir terası','Göl kıyısına açılan bölüm','teras',(56,28))):
    dot(36,y,s,10,8.5,to);t(57,y+2,n_,'PB',14.4,TXT);t(57,y+20,d,'P',12.6,GREY);link(57,y+20,190,to);link(57,y+4,190,to);dot(*g(*pt),s,12.5,10,to);y+=61
p(26,452,'Bir numaraya dokunarak ilgili sayfaya geçebilirsiniz. Kuzey yaklaşık olarak sağdadır.',244,'LI',12.1,16,RUST);rule(26,270,512);t(26,532,'MEKÂNLAR / [1, 2, 3]','PB',10.3,ACC,.5);t(270,532,'05','PB',11.2,TXT,right=True)
side('avlu','MODELDEN   /   01',['Avlunun yedi','hücresi'],['Ön avlunun kenarında, bir sekinin gerisinde yedi hücre sıralanır. Kuzey köşede bir çeşmenin izleri bulundu.','Taş avludan girilen hol, ziyaretçiyi sultanın kabul salonuna götürürdü.'],'ÖN AVLU / [1, 3]',R('avlu'),S('im-008.jpg'),'Büyük Saray ve ön avlu. Kazı Arşivi [1, s. 98].','Hücre kapılarının tümü saptanamadı. Taçkapı bezemesi yorumdur.')
side('taht','MODELDEN   /   02',['Tahta çıkan','35 santimetre'],['Kabul salonu taş, taht eyvanı kare tuğla döşeliydi. Aradaki 35 cm’lik kot farkı sultanın yerini belirginleştiriyordu.','Eyvanın ön yüzünde ve yanlarında lüster çiniler bulundu. “Fil gözü” alçı pencerelerin renkli camları ışığı boyuyordu.'],'TAHT EYVANI / [1, 3, 6, 7]',R('taht'),S('im-010.jpg'),'Lüster çiniler. Kazı Arşivi [1, s. 112].','Çini desenleri bu model için yeniden çizildi. Tonoz, taht, perde ve halı öneridir.')
side('roda','MODELDEN   /   03',['Bir dolabın','tavus kuşları'],['1966 kazısında, planda R harfiyle gösterilen odada iki alçı niş yan yana bulundu. Köşelerdeki tavus kuşları kuyruklarını kemerin eğrisine yayar.','Dolap 215 cm yüksekliğinde, 32 cm derinliğindeydi. Modeldeki dolap bu ölçülerle kuruldu.'],'R ODASI / [1, 2]',R('rodasi'),S('im-012.jpg'),'Nişler yerinde. K. Otto-Dorn’dan aktaran Y. Acıoğlu [2, s. 4].','Kabartmalar parçalardan sadeleştirildi. Raflardaki eşya sahne için eklendi.')
# 9 kiyi yolu
wide('ksaray','KIYI YOLU','Hamamdan Küçük Saray’a')
for k,(n_,h,ph,cp,tx) in enumerate(((R('hamam'),'Sultanî hamam','im-013.jpg','Sekili yol. Kazı Arşivi [1, s. 100].','Yolun Büyük Saray’a vardığı yerdeki hamamın zemini tuğla ayaklar üzerindeydi; altından sıcak hava geçerdi. Bir kurnanın altında firuze sırlı çini parçası bulundu.'),(R('kdis'),'Kesme taşlı köşk','im-014.jpg','Küçük Saray. Kazı Arşivi [1, s. 101].','Kalın duvarlar, merdiven izi ve yukarıdan inen pişmiş toprak borular bir üst kat olasılığını güçlendirir. Model bu yüzden iki katlıdır.'),(R('gecit'),'Göle inen geçit','im-015.jpg','Küçük Saray planı. Y. Acıoğlu [2, s. 9, çizim 2].','Köşkün avlusundan ayrılan korunaklı geçit kayıkhaneye iner. Sultan ve ailesi teknelere ana avluya karışmadan ulaşabilirdi.'))):
    x=27+k*367;im(n_,x,120,347,231);t(x,376,h,'L',20,TXT);im(S(ph),x,392,104,76,'cover' if k<2 else 'fit',bg=WH);p(x+116,402,tx,231,z=12,ld=15.4);p(x,480,cp,104,'P',9,10.6,GREY)
foot('Hamam, sekili yol ve kat tartışması [1, s. 99–102]. Küçük Saray ile kayıkhane arasındaki bağlantı [4, 5].')
side('kic','MODELDEN   /   04',['Köşkün göle','bakan sofası'],['Küçük Saray sultanın ve ailesinin daha kapalı dünyasıydı. Kareye yakın planda hol, sofa ve odalar birbirine açılır.','Sofanın göl yönündeki açıklığı gün doğumunda bütün mekânı aydınlatır.'],'KÜÇÜK SARAY / [1, 2, 4]',R('kic'),S('im-015.jpg'),'Küçük Saray planı. Y. Acıoğlu [2, s. 9, çizim 2].','Oda işlevleri ve döşeme düzeni kesin değildir. Sedir ve halılar öneridir.')
side('kayikhane','MODELDEN   /   05',['İki göz,','iki ayrı iş'],['Kayıkhanenin iki gözü aynı derinlikte değildi. Biri teknelerin çekilip saklanmasına, diğeri kızakla göle indirilmesine ayrılmış olmalı.'],'KAYIKHANE / [1, 5]',R('kayikhane'),S('im-017.jpg'),'Karadan göle doğru kayıkhane. Kazı Arşivi [1, s. 103].','Cephedeki tonozlar, tuğla kemerler, iskele ve tekneler tasvir için yorumlandı.')
side('kayikic','MODELDEN   /   06',['Tonozun','içinden göl'],['Aynı yapıya bu kez içeriden bakın. Kemerli açıklık gölü çerçeveler, sudan yansıyan ışık tonozda dolaşır.','Karadan gelen biri ahşap yürüme yolunu izleyerek iskeleye kadar çıkabilir.'],'KAYIKHANE / [1, 5]',R('kayikic'),None,None,'Takviye kemerlerinin sayısı ve ahşap yol öneridir. Alt duvar çizgisi plana uyar.')
side('teras','MODELDEN   /   07',['Günün son','ışığında'],['Taht eyvanından ve özel dairelerden çıkılan teras, sarayın göle açıldığı yerdi. Kıyıdaki güçlü istinat duvarları bu düzlüğü taşıyordu.','Kenarlarda yapı izleri var. Neye ait olduklarını söylemek için kanıt yetersiz.'],'SEYİR TERASI / [1, 3, 9]',R('teras'),S('im-019.jpg'),'Yarımada, sazlıklar ve göl. Kazı Arşivi [1, s. 97].','Gökyüzü, uzak dağlar, adalar ve kandiller temsilidir.')
# 14 isik
wide('isik','AYNI BAKIŞ, DÖRT SAAT','Küçük Saray’da bir gün');x0=27;w=532;h=177
for k,(n_,h1,d) in enumerate((('gun1','Şafak','Güneş gölün üzerinden doğar.'),('gun2','Öğle','Kesme taş en açık rengindedir.'),('gun3','Gün batımı','Işık Anamas Dağları’na çekilir.'),('gun4','Gece','Pencerelerde kandil, gökte yıldız.'))):
    x=27+(k%2)*549;y=118+(k//2)*198;im(R(n_),x,y,w,h,focus=(.5,.62));q=t(x,y+h+14,h1,'PB',12.5,ACC);t(x+q+10,y+h+14,d,'P',12,TXT)
foot('Kamera dört karede de aynıdır; yalnızca güneş, gökyüzü ve kandiller değişir. Görünüm temsilidir.')
import json
G=json.load(open('gs/sonuc.json')) if os.path.exists('gs/sonuc.json') else dict(n='—',kare='—',psnr='—',it='—')
# 15 3dgs
wide('splat','3D GAUSSIAN SPLATTING','Saray, ışık beneklerinden');im('gs/pdf_splat.png',27,120,532,355);im('gs/pdf_cycles.png',576,120,532,355)
t(27,494,'Gauss benekleri','PB',12.5,ACC);t(27+112,494,f'{G["n"]} benek. Eğitimde hiç görmediği bir kamera.','P',12,TXT);t(576,494,'Aynı kameradan asıl model','PB',12.5,ACC);t(576+178,494,f'İki kare arasındaki benzerlik: PSNR {G["psnr"]} dB.','P',12,TXT)
foot(f'Splat, modelden alınan {G["kare"]} kareyle ve {G["it"]} adımda eğitildi. Saray bugün yıkık olduğu için gerçek fotoğraftan eğitilemez.')
# 16 kaynak
wide('kaynak','BELGELER / YÖNTEM','Sarayın ne kadarını biliyoruz?',True)
for k,(h1,b_) in enumerate((('Plandan gelen','Büyük Saray, Küçük Saray ve kayıkhanenin duvar izleri, eyvan kotu, R odası dolabının ölçüleri, döşeme türleri ve yapıların kıyıdaki yerleşimi.'),('Bizim önerimiz','Duvar yükseklikleri, çatılar, üst kat, pencerelerin yeri, taçkapı, çini dizilişi, eşyalar, bitkiler ve diğer binalar. Bunlar kazı bulgusu sayılmaz.'),('Tek model','Sahnelerin hepsi aynı ölçülü modelden, gerçek ışık hesabıyla çekildi. Model gezilebilir; kapılar ve merdivenler geçişe açıktır.'))):x=27+k*368;t(x,130,h1,'PB',14.4,GOLD);p(x,150,b_,336,z=13,ld=17.4,col=LT)
rule(27,1108,232,DRULE);t(27,254,'Kaynağı açmak için başlığı seçin.','LI',14,LT)
SR=[('M. Çeken ve A. Yavaş • Keykubad’ın Saray Şehri: Kubadabad','Beyşehir Araştırmaları, ed. H. Muşmal, 2021, s. 95–115. Kazı Arşivi.','https://www.beysehir.bel.tr/yayinlar/164026827796630941561.pdf#page=96'),('Y. Acıoğlu • Kubad Abad Sarayı Alçı Buluntuları','Sanat Tarihi Dergisi, XXIII/2, 2014, s. 1–11. Çizim 1–2, resim 1–4.','https://dergipark.org.tr/tr/download/article-file/152419#page=3'),('Kubadabad Saray Külliyesi Kazısı • Büyük Saray','Avlular, yedi hücre, özel daireler ve sultanî hamam.','https://www.kubadabad.com/buyuk-saray'),('Kubadabad Saray Külliyesi Kazısı • Küçük Saray','Kesme taş cephe, hol, sofa ve oda düzeni.','https://www.kubadabad.com/kucuk-saray'),('Kubadabad Saray Külliyesi Kazısı • Kayıkhane','İki gözün işlevi ve saraydan suya inen yol.','https://www.kubadabad.com/tersane'),('K. Uğurlu • Kubâdâbâd Sarayı','TDV İslâm Ansiklopedisi, 2002. Eyvan kotu, tuğla ölçüsü ve perde.','https://islamansiklopedisi.org.tr/kubadabad-sarayi'),('Discover Islamic Art • Yıldız Çiniler','Karatay Medresesi Müzesi, envanter 2426, 2828, 2425, 1143.','https://islamicart.museumwnf.org/database_item.php?id=object%3BISL%3Btr%3BMus01_C%3B14%3Btr'),('Konya Büyükşehir Belediyesi • Gölyaka sit alanı paftası','Konya İl Bütününde Koruma Odaklı Planlama Çalışmaları, 2016, s. 113.','https://www.tarihikentlerbirligi.org/wp-content/uploads/Tarihi-Kentler-Birli%C4%9Fi_May%C4%B1s.pdf#page=113'),('M. Akok • Konya’da Alâiddin Köşkü Selçuk Saray ve Köşkleri','Türk Etnografya Dergisi, 1968, s. 59–60 ve 71–73, resim 15–17.','https://dergipark.org.tr/tr/download/article-file/2158383#page=26'),('A. Yavuzyılmaz • Konya’da Selçuklu Sanatına Yönelik Arkeolojik Kazılar','Selçuklu Araştırmaları Dergisi, 18, 2023, s. 218, çizim 13 ve 14.','https://dergipark.org.tr/tr/download/article-file/3229482#page=38'),('Discover Islamic Art • Kubadabad Sarayı','Anıt sayfası: plan, fotoğraflar ve kısa tarihçe.','https://islamicart.museumwnf.org/database_item.php?id=monument;ISL;tr;Mon01;5;en'),('Poly Haven • Doku ve gökyüzü görüntüleri','Taş, tuğla, ahşap, sıva ve gökyüzü haritaları. CC0 lisanslı.','https://polyhaven.com')]
for k,(a_,b_,u) in enumerate(SR):
    x=27 if k<6 else 582;y=280+(k%6)*38.5;t(x,y,f'[{k+1}]','PB',11.4,GOLD);t(x+31,y,a_,'PB',12.6,CREAM);t(x+31,y+15.5,b_,'P',11,LT);c.linkURL(u,(x,H-y-19,x+500,H-y+11),relative=0,thickness=0)
foot('GÖLYAKA • BEYŞEHİR GÖLÜ   /   25 ARALIK 2026','PLANA DÖN  ›','plan',True)
c.save();print('sayfa',no,round(os.path.getsize(OUT)/1e6,1),'MB')
