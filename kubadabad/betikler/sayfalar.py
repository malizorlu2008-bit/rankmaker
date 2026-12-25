# ---- 1 kapak
im('kapak',0,0,W,H)
t(54,150,'Kubadabad','B',128,BEY,cs=-2.5)
p(60,184,'Alâeddin Keykubad’ın Beyşehir Gölü kıyısındaki sarayı. Kazı planlarından ölçülerek kurulan üç boyutlu modeliyle.',430,'B',17,23,BEY)
son()
# ---- 2 yildiz 1:1
rect(0,0,W,H,GLZ);im('r/c_oturan.jpg',0,0,H,H,zoom=1.15,dpi=150)
x=H+62;y=bas(x,112,'Gölü gören sultan sarayın planını kendi eliyle çizdi.',500,42)
y=p(x,y+14,'Selçuklu tarihçisi İbn Bibi anlatır: Sultan Alâeddin Keykubad’ın yolu Beyşehir Gölü’nün batı kıyısına, Anamas Dağları’nın eteğine düşer. Yere hayran kalır: “Cennet gibi güzel bir dağ eteği. Yoksa gök oranın toprağına amber mi saçmış?”\nOrada bir saray kurulmasını emreder, taslağını kendisi çizer. İşi av emiri, nakkaş ve mimar Sadeddin Köpek’e verir. İnşaat 1226’da başlar. 1228’de sultana sarayın tamamlandığı haberi ulaşır; ek yapıların yapımı sonraki yıllarda da sürer.\nSarayı benzersiz yapan, duvarlarını kaplayan çinilerdir. Yıldızların içinde sultanlar, sirenler, çift başlı kartallar, tavuslar ve av hayvanları vardır. İbn Bibi bu duvarların “kıskançlıktan gök kuşağının rengini solduran” güzelliğini, firuze ve lacivert döşemelerini över.',500,'B',15,21.5)
not_(x,H-62,'Soldaki yıldız gerçek boyutundadır: 23 cm. Kubadabad yıldızlarının en yaygın ölçüsü budur. Desen bu kitap için, bağdaş kurmuş nar tutan figür tipine göre yeniden çizildi; bir müze parçasının kopyası değildir.',500)
son()
# ---- 3 vaziyet 1:1000
pm=MM*.8;X0,Y0=-505,72;f=lambda a,b:((a-X0)*pm,H-(Y0-b)*pm)
rect(0,0,W,H,GLZ)
dolu(J['gol'],f,KOB)
for l,q in J['es'].items():
    v=float(l)
    if v==0 or abs(v)<.4:continue
    c.setStrokeColor(X('#3A4C93') if v<0 else X('#BFC4BE'));c.setLineWidth(.55 if v%5==0 else .28)
    for s_ in q:
        if len(s_)<8:continue
        o=c.beginPath();o.moveTo(*f(*s_[0]));[o.lineTo(*f(*k)) for k in s_[1:]];c.drawPath(o,1,0)
V_=J['vaziyet']
def grup(k,col,st=None):
    for n,d in sorted(V_.items(),key=lambda z:z[1]['z']):
        if k(n,d):dolu(d['p'],f,col,st,.25)
grup(lambda n,d:n.startswith(('Teras_Dol','Teras_Doseme')),X('#DAD6CB'));grup(lambda n,d:n.startswith(('Yol_Seki','Zemin_avlu')),X('#E3DDCF'))
grup(lambda n,d:n.startswith(('Sur_','Gurlevi','Gol_Duvari','KS_LDuvar','Teras_Ist','Teras_Pay','AnaKapi_Govde','KH_Pay')) and 'Harpusta' not in n,INK)
grup(lambda n,d:d['c']=='TaliYapilar' and n.endswith('_Duvar'),PAT)
grup(lambda n,d:d['c']=='TaliYapilar' and n.endswith('_Dam'),PAT)
grup(lambda n,d:n.startswith(('Revak_','KS_Oda_Dam')) and n.endswith('Dam'),X('#8E9299'))
grup(lambda n,d:n.startswith(('Dam_','Hamam_Dam','KS_Dam','KH_Dam','KS_Basamak','KS_Merdiven')) and 'Alt' not in n,TUR,GLZ)
def yr(X1,Y1,s,col=INK,al='c',z=10.5,ff='S'):a,b=f(X1,Y1);et(a,H-b,s,col,al,z,ff)
yr(30,9,'Büyük Saray',INK,z=14,ff='SB');yr(-5,-140,'Küçük Saray',GLZ,'l',z=14,ff='SB');yr(-64,-172,'Kayıkhane',GLZ,'l',z=14,ff='SB')
yr(8,-65,'Hamam',GLZ,'l') if 0 else None
yr(-52,-84,'Sekili yol',INK,'r');yr(-279,-186,'Gürlevi göleti',GLZ,'c',13,'BI');yr(-229,-222,'Göle uzanan duvar',GLZ,'l');yr(10,-188,'Beyşehir Gölü',GLZ,'c',26,'BI')
import yapilar_ad as YA
for ad,(a,b),al in YA.AD:yr(a,b,ad,INK,al)
bas(54,78,'Surlu bir küçük şehir',330,40) if 0 else t(54,84,'Surlu küçük bir şehir','B',40,INK,cs=-.5)
p(54,122,'İçkale göle doğru uzanan kayalık burnu kaplar. Büyük Saray kuzeyde, yüksek bir terasın üstündedir. Oradan güneye, iki duvar arasında korunan sekili yol iner; Küçük Saray’ın avlusuna, kayıkhaneye ve batıdaki köşklere bağlanır. Kara tarafındaki duvar yüksektir, göl tarafındaki alçaktır.\nTepenin eğimi, kıyı çizgisi, Gürlevi göleti ve göle uzanan 163 metrelik duvar, Curtis Campaigne’in 1965’te ölçtüğü arazi haritasından işlendi.',296,'B',13,18)
olcek(54,H-36,pm,100,'1:1250',INK);a,b=W-46,58
c.setStrokeColor(INK);c.setLineWidth(1);cz((a-34,b),(a,b),INK,1);cz((a,b),(a-8,b-4),INK,1);cz((a,b),(a-8,b+4),INK,1);t(a-40,b+4,'K','SB',12,INK,'r')
son()
# ---- 4 hava
im('hava',0,0,W,H)
son()
# ---- 5 Buyuk Saray plani 1:250
rect(0,0,W,H,GLZ);k0=J['bs_plan']['kutu'];pm=4*MM;ox,oy=W-(k0[1]-k0[0])*pm-14,(H-(k0[3]-k0[2])*pm)/2;f=lambda a,b:(ox+(a-k0[0])*pm,H-(oy+(k0[3]-b)*pm))
png('r/al_bs_plan.png',ox,oy,(k0[1]-k0[0])*pm,(k0[3]-k0[2])*pm)
for n,q in J['bs_plan']['p'].items():
    if not n.startswith(('Sur_Bag','AnaKapi','Kapi','Tackapi_Kanat','BS_Parm','Sur_Yol')) :dolu(q,f,INK)
def yp(x,y,s,col=INK,z=10,ff='SB'):a,b=f(x,-y);et(a,H-b+3,s,col,'c',z,ff)
for x,y,s in((14,14,'Avlu'),(24.2,9.6,'Giriş'),(34,12.8,'Kabul|salonu'),(44.2,11.6,'Taht|eyvanı'),(39.4,20.4,'Harem|holü'),(39.4,28,'Harem|eyvanı'),(46,19.6,'Alçı|dolaplı oda'),(62,24,'Teras'),(43.6,4.2,'Oda'),(25.4,4.6,'Oda'),(32.4,4.6,'Oda'),(26,27.4,'Oda'),(32.4,27.4,'Oda'),(46,28,'Oda'),(13.2,37.5,'Hamam'),(4,16.3,'')):yp(x,y,s,BEY if s in('Oda','Taht|eyvanı','Harem|eyvanı','Alçı|dolaplı oda') else INK)
w=292;y=bas(40,84,'Büyük Saray',w,40);y=p(40,y+8,'Yaklaşık 50 × 55 metrelik bir teras gölü doldurarak kazanıldı, kıyısı üçgen payandalarla tutuldu. Saray terasın gerisinde tek katlı, kalın moloz duvarlı bir kütledir.\nDüzen dıştan içe mahremleşir. Önce hücrelerin sıralandığı büyük avlu, sonra taçkapı ve giriş holü, sonra kabul salonu ve taht eyvanı. Göl tarafında kendi holü ve eyvanıyla harem.\nKazı raporları salona “Şeref Avlusu” der. Üstünün açık mı kapalı mı olduğu kesin değildir. Modelde ahşap kirişli düz damla örtülü.\nZeminler ayrımı izler: odalar ve eyvanlar tuğla, avlu, giriş, salon ve harem holü taş.',w,'B',13,18)
olcek(40,H-36,pm,20,'1:250',INK,4)
son()
# ---- 6 kesitler 1:200
rect(0,0,W,H,GLZ);pm=5*MM
def kesit(k,ox,top,u0,u1,v0,v1,su=True,atla=(),dol=None):
    K=J[k];b=K['kutu'];f=lambda a,z:(ox+(a-u0)*pm,H-(top+(v1-z)*pm));c.saveState();q=c.beginPath();q.rect(ox,H-top-(v1-v0)*pm,(u1-u0)*pm,(v1-v0)*pm);c.clipPath(q,stroke=0)
    z=[(a,h) for a,h in K['zemin']]
    if su:c.setFillColor(KOB);a0,b0=f(u0,0);a1,b1=f(u1,v0);c.rect(a0,b1,a1-a0,b0-b1,0,1)
    png(f'r/al_{k}.png',ox+(b[0]-u0)*pm,top+(v1-b[3])*pm,(b[1]-b[0])*pm,(b[3]-b[2])*pm)
    if dol:dolu([[[(dol[0],-1),(dol[1],-1),(dol[1],7.1),(dol[0],7.1)]]],f,X('#CFC8B8'))
    dolu([[[(u0-2,v0-2)]+[(a,h) for a,h in z]+[(u1+2,v0-2)]]],f,X('#CFC8B8'))
    for n,q in K['p'].items():
        if n.startswith(atla):continue
        dolu(q,f,X('#CFC8B8') if n.startswith('Teras_Dolgu') else INK)
    c.restoreState();return f
fA=kesit('bs_kesitA',0,96,-8,88,-1,16.6,True,('BatiAvlu','Sur_Bag','Gol_Duv','Gurlevi'),(22,75));fB=kesit('bs_kesitB',0,384,-14,82,-1,16.6,True,(),(0.5,44.5))
t(54,56,'Kapıdan tahta, tahttan göle','B',34,INK,cs=-.4);not_(W-420,44,'İki kesit de modelin gerçekten kesilmesiyle elde edildi, ölçek 1:200. Büyük Saray’da kazı ekibi altı metreye varan tavan yüksekliği öngörür; kabul salonu buna göre kuruldu. Öteki yükseklikler kestirimdir.',366)
def eA(F,x,z,s,col=INK):a,b=F(x,z);et(a,H-b,s,col,'c',11,'SB')
for x,z,s in((3.5,13.2,'Hücre'),(13.5,14.8,'Avlu'),(24.4,14.2,'Giriş'),(33.4,15.6,'Kabul salonu'),(44.4,16.2,'Taht eyvanı'),(62,13.4,'Teras')):eA(fA,x,z,s)
for x,z,s in((4.4,13.8,'Oda'),(12.6,16.3,'Kabul salonu'),(21.2,13.6,'Harem holü'),(28.4,15.6,'Harem eyvanı'),(39.6,13.4,'Teras')):eA(fB,x,z,s)
eA(fB,70,2.6,'Beyşehir Gölü')
olcek(54,H-24,pm,20,'',INK,4)
son()
# ---- 7 avlu
im('avlu',330,0,W-330,H,.6,.5);rect(0,0,330,H,TUR)
y=bas(42,90,'Avludan kapıya',250,38,BEY);p(42,y+8,'Kara tarafındaki kapıdan taş döşeli avluya girilir. Güney kenarında yedi hücre sıralanır. Kuzeyinde saray kütlesi yükselir, taçkapı ondan öne çıkar.\nDışarıda çini yoktur. Duvarlar moloz taştır, aralarına ahşap hatıl yatırılmıştır, köşeler ve kapı söveleri tuğladır. Hepsinin üstüne saman katkılı sıva çekilmiştir. Renk, içeri girene saklanır.\nTaçkapının süsü hakkında güvenilir bir buluntu yok. Bu yüzden modelde düz kesme taş çerçeve ve tuğla kemerden ibarettir.',250,'B',14,19.5,BEY)
son()
# ---- 8 taht
im('taht',0,0,W,H-168,.5,.55);rect(0,H-168,W,168,INK)
t(54,H-104,'Taht eyvanı','B',44,BEY,cs=-.5)
p(322,H-126,'Salonun kuzeyinde, bir basamak yüksekte sultanın eyvanı durur. Kazıda eyvanın ön yüzünde ve yan duvarlarında perdahlı, yani altın gibi parlayan çiniler yerinde bulundu. Salonun kendisi mavi, firuze ve mor sır altı çinilerle kaplıydı.',480,'B',13.5,18.5,BEY)
p(850,H-126,'Salon ile ucundaki yüksek eyvan, İç Asya ve İran saraylarının kabul düzenidir. Tahtın kendisinden iz kalmadığı için model boş bırakır.',456,'B',13.5,18.5,BEY)
son()
# ---- 9 harem + dolap
im('harem',0,0,W*.62,H,.5,.5);x=W*.62;im('rodasi',x,0,W-x,H*.54,.5,.4);rect(x,H*.54,W-x,H*.46,PAT)
t(x+34,H*.54+54,'Harem','B',34,BEY);p(x+34,H*.54+86,'Harem holü göle açılan bir eyvanla biter. Holün kuzeyindeki odada, güney duvarına gömülü alçı bir dolap bulundu: 215 cm yüksek, 32 cm derin, dört gözlü. Üst bölümde avcı süvariler, köşelerde tavuslar vardı. Katharina Otto-Dorn’un kazısında yerinde bulundu. Ölçüler yayından; kabartmalar sadeleştirildi.',W-x-68,'B',13,17.8,BEY)
son()
# ---- 10 hamam
im('hamam',0,0,W-360,H,.5,.5);rect(W-360,0,360,H,GLZ);x=W-324
y=bas(x,90,'Hamam',280,40);y=p(x,y+8,'Avlunun göl tarafına yaslanan küçük bir hamam. Duvarları tuğladır. Soyunmalık, ılıklık ve sıcaklık birbirine dar kapılarla bağlanır.\nSıcaklıkta üç kurna yeri saptandı. Duvarların alt kısmını yıldız ve haç çiniler kaplıyordu; burada firuze sır altına siyahla bezenmiş haçlar kullanılmıştı.\nÖrtüsü ayakta değildi. Modeldeki kubbeler, dönemin hamamlarına bakılarak konmuş bir tahmindir.',280,'B',14,19.5)
im('r/c_geo.jpg',x,H-176,140,140,zoom=1.2);not_(x+154,H-160,'Geometrik ağ desenli yıldız ve firuze haçlar.',120)
son()
# ---- 11 sekili yol
im('sekili',0,0,W,H,.5,.5)
rect(W-450,H-236,450,236,GLZ);t(W-418,H-184,'Sekili yol','B',36,INK);p(W-418,H-132,'Büyük Saray’ı içkalenin geri kalanına bağlayan taş döşeli yol. Kara tarafındaki sur boyunca yükseltilmiş bir seki uzanır. Yolun iki yanındaki duvarlar temel düzeyinde izlenebiliyor; yükseklikleri modelde kestirimdir.',386,'B',13.5,18.5)
son()
# ---- 12 kucuk saray plan + portal
im('kportal',0,0,W*.5,H*.54,.4,.6);rect(0,H*.54,W*.5,H*.46,KOB)
t(44,H*.54+58,'Küçük Saray','B',40,BEY,cs=-.5)
p(44,H*.54+92,'Güneyde, kendi avlusunun içinde. Büyük Saray’ın moloz duvarlarına karşılık burada içte ve dışta düzgün kesme taş kullanılmıştır. Göl ve güney kenarında tek sıra ayaklı bir revak avluyu çevirir.\nİki yanı taş sekili, eyvan biçimli kapıdan bir ön mekâna girilir. Buradan duvar içinde dar bir merdiven, dışarıda kuzeydoğu köşesinden bir merdiven daha yukarı çıkar: burada büyük olasılıkla bir üst kat vardı. Biçimini gösteren iz kalmadığı için model alt katın damında durur.',W*.5-88,'B',13.5,18.5,BEY)
rect(W*.5,0,W*.5,H,GLZ);k0=J['ks_plan']['kutu'];pm=8*MM*.9;pm=1000/165*MM;ox=W*.5+(W*.5-(k0[1]-k0[0])*pm)/2;oy=(H-(k0[3]-k0[2])*pm)/2-8;f=lambda a,b:(ox+(a-k0[0])*pm,H-(oy+(k0[3]-b)*pm))
png('r/al_ks_plan.png',ox,oy,(k0[1]-k0[0])*pm,(k0[3]-k0[2])*pm)
for n,q in J['ks_plan']['p'].items():
    if 'Revzen' not in n and 'IcBas' not in n:dolu(q,f,INK)
for a,b,s in YA.KS:x_,y_=f(a,b);et(x_,H-y_,s,BEY if s not in('Giriş','Ön mekân') else INK,'c',11.5,'SB')
olcek(W*.5+36,H-34,pm,10,'1:165',INK,5)
son()
# ---- 13 kucuk saray ici + kesit
im('kic',0,0,W*.5,H,.5,.5);rect(W*.5,0,W*.5,H,GLZ);pm=8*MM;K=J['ks_kesit2'];ux0=W*.5+20;u0,u1,v0,v1=K['kutu'];top=34;f=lambda a,z:(ux0+(a+4.2)*pm,H-(top+(17-z)*pm+8))
c.saveState();q=c.beginPath();q.rect(W*.5,0,W*.5,H);c.clipPath(q,stroke=0)
png('r/al_ks_kesit2.png',ux0+(u0+4.2)*pm,top+(17-v1)*pm+8,(u1-u0)*pm,(v1-v0)*pm)
dolu([[[(-9,5.2)]+[(a,h) for a,h in K['zemin'] if a<33]+[(34,5.2)]]],f,X('#CFC8B8'))
for n,q in K['p'].items():dolu(q,f,INK,INK,.4)
c.restoreState()
yb=top+(17-5.2)*pm+8;rect(W*.5,yb,W*.5,H-yb,GLZ)
t(W*.5+40,yb+50,'Harabeden okunan','B',32,INK,cs=-.4)
p(W*.5+40,yb+76,'Küçük Saray, külliyenin en çok ayakta kalan yapısıdır. Göl tarafındaki iki kemerli köşe locası ve tonozların başlangıcı bugün de görülür. Pürüzlü görünen yüzey duvarın moloz çekirdeğidir; dökülen kaplama düzgün kesme taştı.',290,'B',13.5,18.5)
p(W*.5+362,yb+76,'Campaigne’in kesiti yerinde duran duvarları ölçer: üzengi 3–3,5, tonoz tepeleri 5,6–6,9 metre. Kesme taşın üstünde bir tuğla kuşak dolanır, tonoz ondan başlar. Model bu ölçülerle kuruldu.',278,'B',13.5,18.5)
olcek(W*.5+40,H-26,pm,10,'1:125',INK,5)
son()
# ---- 14 kayikhane
im('kayikhane',0,0,W*.64,H,.45,.5);x=W*.64;im('kayikic',x,H*.70,W-x,H*.30,.5,.6);rect(x,0,W-x,H*.70,GLZ)
y=bas(x+34,70,'Kayıkhane',W-x-68,38);y=p(x+34,y+4,'Sultanın kayıkları suyun içine giren iki gözlü bir yapıya çekiliyordu. Bilinen tek Selçuklu göl tersanesidir. Yüksek taş kaidesinde Roma döneminden kalma bloklar kullanılmıştır. İki gözün de tonozlu olduğu düşünülüyor; kuzeydekinin ortasında alçak bir bölme duvarı var.\nKatharina Otto-Dorn, daha güneyde göle 163 metre uzanan bir duvar kalıntısından söz eder; limanı dalgadan koruyor olmalı. 1965 arazi haritasında yeri bellidir: Gürlevi göletini çeviren duvardan başlayıp göle iner. Modele oradan işlendi; suyun üstündeki yüksekliği kestirimdir.',W-x-68,'B',13.5,18.5)
son()
# ---- 15 dort vakit
for i,(v,s) in enumerate((('gun1','Sabah'),('gun2','Öğle'),('gun3','Akşam'),('gun4','Gece'))):
    P=yol(v);a=Image.open(P).convert('RGB') if P else Image.new('RGB',(1200,600),(100+20*i,120,140));n=a.width/4;q=a.crop((int(i*n),0,int((i+1)*n),a.height));b=io.BytesIO();q.save(b,'JPEG',quality=92,subsampling=0);b.seek(0);c.drawImage(ImageReader(b),i*W/4,0,W/4+.3,H);t(i*W/4+22,H-26,s,'B',22,BEY)
son()
# ---- 16 cini
rect(0,0,W,H,INK);L=('kartal','tavuslar','siren','kosan','balik');s=W/5
for i,m in enumerate(L):im(f'r/c_{m}.jpg',i*s,0,s,s*1.2,.5,.5,zoom=1.02)
T_=(('Çift başlı kartal','Sultanın gücü. Bazı örneklerde göğsünde “es-sultan” yazar.'),('Hayat ağacı ve tavuslar','Cennet bahçesi. Karşılıklı iki kuş, ortada nar dallı ağaç.'),('Siren','Kadın başlı kuş. Uğur ve koruma getirdiğine inanılırdı.'),('Av hayvanları','Dört ayaklılar koşarken çizilir: saray aynı zamanda bir av yeriydi.'),('Balıklar','Göl kıyısı için doğal bir konu; burç işareti olarak da okunur.'))
for i,(a,b) in enumerate(T_):t(i*s+22,s*1.2+38,a,'B',19,BEY);p(i*s+22,s*1.2+60,b,s-44,'B',12.5,17,SOL)
p(22,H-132,'Kubadabad’ın çinileri fritli, beyaz hamurlu karolardır. Usta siyah kontürü fırçayla çeker, içini kobalt, firuze, mor ve yeşille doldurur, üstünü saydam sırla kapatıp fırınlar. Bir kısmında bezeme sırın üstüne perdahla yapılır.',s*2-44,'B',14.5,20,BEY)
p(s*2+22,H-132,'Yıldızların arasını dört kollu haçlar doldurur. Figürler hiçbir zaman tam bakışımlı değildir; aynı konu her karoda yeni baştan çizilmiştir. Duvarda 1,5–2 metre yüksekliğe kadar çıkan bu kaplamalar yer yer yerinde bulundu.',s*2-44,'B',14.5,20,BEY)
not_(s*4+22,H-132,'Buradaki beş desen bu kitap için çizildi ve modelin duvarlarında da kullanıldı. Özgün çiniler Konya Karatay Müzesi’nde.',s-44,SOL,14,17.5)
son()
# ---- 17 teras/ sonra
im('teras',0,0,W,H,.5,.5)
rect(0,0,372,H,INK);y=bas(42,84,'Sonra ne oldu?',290,38,BEY)
p(42,y+6,'Keykubad 1237’de öldü. Yerine geçen oğlu II. Gıyâseddin Keyhusrev döneminde sarayın mimarı Sadeddin Köpek devletin en güçlü ve en korkulan adamı oldu. 1238’in sonlarında, yapımını yönettiği bu sarayda bir ziyafet sırasında öldürüldü.\nSarayın ne zaman terk edildiği kesin bilinmiyor. Damları çöktü, yeri unutuldu.\nZeki Oral üç yıl eski metinleri, vakıf kayıtlarını ve yöreyi taradı; 25 Eylül 1949’da kalıntıları buldu. Katharina Otto-Dorn ve Mehmet Önder 1965–66’da Büyük Saray’ı kazdı. Rüçhan Arık 1980’den 2016’ya kadar kazıyı yönetti. 2017’den beri Muharrem Çeken yürütüyor.',290,'B',14,19.5,BEY)
son()
# ---- 18 bilinen / tahmin
rect(0,0,W/2,H,GLZ);rect(W/2,0,W/2,H,X('#DFE3E6'))
def liste(x,y,L,w):
    for a,b in L:
        t(x,y,a,'BB',13.5,INK);y=p(x+150,y,b,w-150,'B',13,17.5)+7
    return y
t(48,82,'Kazıyla bilinen','B',38,INK,cs=-.4);t(W/2+48,82,'Modelde tahmin olan','B',38,INK,cs=-.4)
liste(48,124,(('Planlar','İki sarayın, hamamın, kayıkhanenin, sekili yolun ve içkaledeki öteki yapıların temel çizgileri. Yayımlanan kazı planlarından ölçüldü.'),('Küçük Saray','Yüksekliği: tonozların başlangıcı ve tepesi, taban kotları; 1965–67 ölçümünden.'),('Arazi','Eşyükseltiler, yüksek su çizgisi, Gürlevi göleti ve göle uzanan duvarın yeri; 1965 haritasından.'),('Duvarlar','Büyük Saray’da hatıllı moloz taş ve tuğla köşeler, Küçük Saray’da moloz çekirdek üstüne kesme taş, hamamda tuğla.'),('Zeminler','Odalarda ve eyvanlarda tuğla; avlu, giriş, salon ve harem holünde taş.'),('Çiniler','Yıldız ve haç düzeni, renkler, konular, 1,5–2 m’lik kaplama yüksekliği, taht eyvanında perdahlı takım.'),('Alçı dolap','Ölçüleri, dört gözü, tavuslu köşeleri ve bulunduğu duvar.'),('Pencereler','Alçı şebeke içinde renkli cam parçaları. Boyut ve yerleri değil, varlıkları bilinir.'),('Su düzeni','Künkler, kurna yerleri, sarnıç ve pis su çukurları.')),W/2-96)
liste(W/2+48,124,(('Yükseklikler','Küçük Saray’ın iç hacimleri dışında tümü. Tonoz açıklıkları, duvar kalınlıkları ve ayakta kalan Selçuklu yapıları ölçü alındı.'),('Üst kat','Küçük Saray’da merdivenler ve düşey künkler ona işaret eder; biçimi bilinmediği için modele konmadı.'),('Damlar','Ahşap kirişli düz toprak dam. Mahmut Akok’un 1968 çizimlerindeki kütle düzeni izlendi.'),('Kabul salonu','Üstü örtülü gösterildi; açık avlu da olabilir.'),('Tonozlar','Büyük Saray’ın eyvanlarında izleri güçlü, biçimleri tamamlama.'),('Kubbeler','Hamamın örtüsü bilinmiyor.'),('Yan yapılar','On beş kadar yapının yalnız planı bilinir. Sade, düz damlı kütleler olarak bırakıldı.'),('Çevre','Ağaçların, kamışların ve kıyının tam yeri; kayıkların biçimi.'),('Konmayanlar','Taht, halı, sedir, kandil, havuz, taçkapı bezemesi. Kanıtı olmadığı için boş bırakıldı.')),W/2-96)
son()
# ---- 19 three.js
rect(0,0,W,H,GLZ)
im('r/web_1.png',0,0,W/2-1,W/3,.5,.5);im('r/web_2.png',W/2+1,0,W/2-1,W/3,.5,.5)
y0=W/3+58;t(48,y0,'İçinde yürünebilir','B',36,INK,cs=-.4)
p(48,y0+28,'Saray gerçek ölçülerinde, metre birimiyle kuruldu. Kapılar geçilebilir, zeminler ve duvarlar çarpışma bilgisi taşır, her bölüm için başlangıç noktası hazırdır. İleride bir oyuna dönüştürülürse model yeniden yapılmadan kullanılabilir.',380,'B',13.5,18.5)
p(478,y0+28,'Yukarıdaki iki görüntü tarayıcıdan alındı. Aynı model three.js ile telefonda ve bilgisayarda açılır, elle döndürülür. On bir bakış noktası arasında dolaşılır; ışık sabahtan geceye değiştirilebilir.',400,'B',13.5,18.5)
p(928,y0+28,'Tarayıcı ışığı anlık hesapladığı için görüntüsü bu kitaptaki ışık izlemeli görüntülerden daha sadedir. Yapıların geometrisi, ölçüleri ve çinileri ikisinde de aynıdır.',384,'B',13.5,18.5)
son()
# ---- 20 kaynaklar
rect(0,0,W,H,KOB);t(54,88,'Kaynaklar','B',40,BEY,cs=-.5)
K_=(('Muharrem Çeken ve Yavaş, Kubadabad bölümü, Beyşehir Araştırmaları, 2021','https://www.beysehir.bel.tr/yayinlar/164026827796630941561.pdf','Planlar, yapıların tanımı, İbn Bibi alıntıları'),
('Otto-Dorn ve Önder kazısı, Curtis Campaigne ölçümleri, 1965–67','https://acikbilim.yok.gov.tr/handle/20.500.12812/323055','“Palace Architecture and Its Rhetoric in Seljuk Anatolia” tezinde: Küçük Saray planı ve kesiti, zemin kaplamaları, arazi haritası'),
('Discover Islamic Art, Kubadabad','https://islamicart.museumwnf.org/database_item.php?id=monument;ISL;tr;Mon01;5;en','Harabenin fotoğrafları; yalnız inceleme için kullanıldı'),
('Mahmut Akok, Kubadabad rölöve ve çizimleri, 1968','https://dergipark.org.tr/tr/download/article-file/2158383','Rölöve, kütle restitüsyonu, pencere camları'),
('Yusuf Acıoğlu, “Kubad Abad Sarayı Alçı Buluntuları”, 2014','https://dergipark.org.tr/tr/download/article-file/152419','Alçı dolabın ölçüleri ve kabartmaları'),
('Zeki Oral, “Kayseri’de Kubadiye Sarayları”, Belleten 68, 1953','https://belleten.gov.tr/tam-metin-pdf/1132/tur','Keşfin öyküsü'),
('Rüstem Bozer, dört kollu yıldız çiniler üzerine, Sanat Tarihi Dergisi, 2022','https://dergipark.org.tr/en/download/article-file/2604245','Karo ölçüleri ve düzeni'),
('Mehmet Önder, “Selçuklu Kubad-Abad Sarayı Çinileri”','https://dergipark.org.tr/tr/download/article-file/285704','Çinilerin konuları ve yerleri'),
('Anadolu Selçuklu Mimarisi, Kubadabad kazıları','https://anadoluselcuklumimarisi.com/tr-tr/kazilar/kubad-abad-sarayi-kazilari','Şebekeler, su düzeni, adalar'),
('TDV İslâm Ansiklopedisi, Kubâdâbâd Sarayı ve Sâdeddin Köpek','https://islamansiklopedisi.org.tr/sadeddin-kopek','Köpek’in ölümü'),
('Das Bild des Orients, Otto-Dorn arşivi','https://das-bild-des-orients.info/en/historical-images/event/Archiv_Otto-Dorn_Tuerkei','1965–66 kazı fotoğrafları; yalnız inceleme için kullanıldı'),
('Hürriyet, Rüçhan Arık ile görüşme, 2014','https://www.hurriyet.com.tr/selcuklu-sarayi-kubadabad-gun-yuzune-cikariliyor-37031089','Kayıkhane'),
('Mimarlık 438, 2021','http://www.mo.org.tr/mimarlikdergisi/index.cfm?sayfa=mimarlik&DergiSayi=438&RecID=5503','Koruma yaklaşımı'))
for i,(a,u,d) in enumerate(K_):
    x=54+(i%2)*640;y=138+(i//2)*72;L=wrap(a,'B',16.5,600)
    for l in L:t(x,y,l,'B',16.5,BEY);y+=18
    t(x,y,d,'S',13.5,X('#C3CBEA'));ww=t(x,y+16,u if len(u)<100 else u[:97]+'…','S',12.5,X('#9FB0EE'));c.linkURL(u,(x,H-y-19,x+ww,H-y+10),relative=0)
not_(54,H-60,'Görüntülerin, planların, kesitlerin ve çini desenlerinin tümü bu kitap için üretildi; başkasına ait fotoğraf kullanılmadı. Yüzey dokuları ve gökyüzleri Poly Haven’dandır (CC0). Kazının resmî sitesi kubadabad.com otomatik erişime kapalı olduğundan okunamadı; bu kitap kazı ekibinin onayını taşımaz.',1200,X('#C3CBEA'),13.5,17)
son()
