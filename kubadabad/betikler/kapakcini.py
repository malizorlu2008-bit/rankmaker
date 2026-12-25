import sys;sys.path.insert(0,'work');import cv2,numpy as np;from cini2 import *
def tek(m,seed,A,B,hk,out,S=1500,f=1):
    c=hac(S,7,hk);n=S;im=c.copy();s=yildiz(m,S*2,seed,A,B,f);s=cv2.resize(s,(S,S),interpolation=cv2.INTER_AREA)
    t=T(S*2,1);mk=cv2.resize(t.mask([(x*.985,y*.985) for x,y in star()]),(S,S),interpolation=cv2.INTER_AREA);g=np.zeros((S*2,S*2),np.uint8);cv2.polylines(g,[t.P([(x*.992,y*.992) for x,y in star()])],True,255,int(S*.0146),cv2.LINE_AA,4);g=cv2.resize(g,(S,S),interpolation=cv2.INTER_AREA)/255.
    im=np.roll(im,(S//2,S//2),(0,1));im=im*(1-mk[...,None])+s*mk[...,None];im=im*(1-g[...,None])+np.array((196,190,176.))*g[...,None]
    b=np.tile(im,(3,3,1));p=int(S*.10);o=b[S-p:2*S+p,S-p:2*S+p];cv2.imwrite(out,np.clip(o,0,255).astype(np.uint8)[...,::-1],[1,93])
tek('oturan',31,KOB,TUR,'kob','r/c_oturan.jpg')
for k,(m,s,A,B,h) in enumerate((('kartal',12,TUR,KOB,'kob'),('tavuslar',5,KOB,TUR,'tur'),('siren',7,TUR,KOB,'kob'),('kosan',9,KOB,TUR,'tur'),('balik',3,KOB,TUR,'kob'),('geo',4,KOB,TUR,'tur'))):tek(m,s,A,B,h,f'r/c_{m}.jpg',900)
