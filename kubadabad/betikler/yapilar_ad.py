from yapilar import I,poli
def _u(n,s,dx=0,dy=3,al='c',alt=0):b=poli(n).bounds;return (s,((b[0]+b[2])/2+dx,(b[1]-dy-3) if alt else b[3]+dy),al)
AD=[_u('Kosklu_Hamam','Hamamlı köşk',27,-9,'l'),_u('UcMekanli','Üç mekânlı yapı',14,14,'l',1),_u('Batikosku','Batı köşkü',12,-12,'l'),_u('BuyukDikdortgen','Dikdörtgen yapı',-6,2),_u('Bina15','Avlak yapısı',-10,2,'r',1),_u('BatiAvlu','Batı avlusu',10,4),_u('Bina10','Köşk',0,3),_u('Bina12_dogu','Köşk',4,3),('Köprülü kapı',(I(388,166)[0]+2,I(388,166)[1]+8),'c')]
KS=[(3.0,-4.35,'Giriş'),(11.6,-4.4,'Ön mekân'),(11.6,-11.5,'Orta mekân'),(11.6,-18.7,'Eyvan'),(4.6,-14,'Oda'),(18.9,-14.6,'Oda'),(19,-4.6,'Oda'),(5.9,-20.4,'Loca'),(17.3,-20.4,'Loca')]
