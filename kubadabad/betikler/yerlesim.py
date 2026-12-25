"""Vaziyet plani (Ceken) piksel -> yerel metre. X=kuzey(yakl.), Y=bati(kara), -Y=gol. Orijin: Buyuk Saray avlusunun guneybati kosesi."""
import numpy as np,math
def fit(src,dst,rigid=False):
    a=np.array(src,float);b=np.array(dst,float);a[:,1]*=1;ca,cb=a.mean(0),b.mean(0);A,Bm=a-ca,b-cb
    z=lambda q:q[:,0]+1j*q[:,1];k=(np.conj(z(A))*z(Bm)).sum()/(abs(z(A))**2).sum()
    if rigid:k/=abs(k)
    t=cb[0]+1j*cb[1]-k*(ca[0]+1j*ca[1]);return k,t
_k,_t=fit([(100,-425),(62,-592),(352,-655),(378,-530)],[(76.5,-44.6),(73.6,0),(0,0),(0,-33.3)])
def px(u,v):w=_k*(u-1j*v)+_t;return (w.real,w.imag)
KSk,KSt=fit([(0,0),(22.7,0),(23,-19),(0,-19)],[px(690,237),px(605,255),px(586,180),px(674,165)],True)
if __name__=='__main__':print('olcek m/px',abs(_k),1/abs(_k),math.degrees(np.angle(_k)),'KS',KSt,math.degrees(np.angle(KSk)));print(px(742,119),px(815,193),px(885,125),px(820,50))
